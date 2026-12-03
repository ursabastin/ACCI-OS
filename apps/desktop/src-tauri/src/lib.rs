use axum::{
    extract::State,
    http::{HeaderMap, StatusCode},
    routing::{get, post, put},
    Json, Router,
};
use serde::{Deserialize, Serialize};
use std::{
    collections::HashMap,
    sync::{Arc, Mutex},
};
use tower_http::cors::CorsLayer;

#[derive(Default)]
struct LanSyncState {
    pairing_token: String,
    seq: u64,
    docs: HashMap<String, (u64, String, serde_json::Value)>,
    blobs: HashMap<String, String>,
}

#[derive(Serialize)]
struct LanInfo {
    lan_url: String,
    pairing_token: String,
}

#[derive(Deserialize)]
struct PushBody {
    records: HashMap<String, Vec<serde_json::Value>>,
}

#[derive(Deserialize)]
struct BlobBody {
    data: String,
}

fn check_token(headers: &HeaderMap, expected: &str) -> Result<(), StatusCode> {
    match headers.get("x-bca-sync-token").and_then(|v| v.to_str().ok()) {
        Some(tok) if tok == expected => Ok(()),
        _ => Err(StatusCode::UNAUTHORIZED),
    }
}

async fn lan_push(
    State(state): State<Arc<Mutex<LanSyncState>>>,
    headers: HeaderMap,
    Json(body): Json<PushBody>,
) -> Result<Json<serde_json::Value>, StatusCode> {
    let mut guard = state.lock().map_err(|_| StatusCode::INTERNAL_SERVER_ERROR)?;
    check_token(&headers, &guard.pairing_token)?;

    for (table, items) in body.records {
        for item in items {
            if let Some(id) = item.get("id").and_then(|v| v.as_str()) {
                guard.seq += 1;
                let s = guard.seq;
                guard.docs.insert(format!("{}:{}", table, id), (s, table.clone(), item));
            }
        }
    }
    Ok(Json(serde_json::json!({ "latestSeq": guard.seq })))
}

async fn lan_pull(
    State(state): State<Arc<Mutex<LanSyncState>>>,
    headers: HeaderMap,
) -> Result<Json<serde_json::Value>, StatusCode> {
    let guard = state.lock().map_err(|_| StatusCode::INTERNAL_SERVER_ERROR)?;
    check_token(&headers, &guard.pairing_token)?;

    let mut grouped: HashMap<String, Vec<serde_json::Value>> = HashMap::new();
    for (_k, (_seq, table, val)) in &guard.docs {
        grouped.entry(table.clone()).or_default().push(val.clone());
    }
    Ok(Json(serde_json::json!({
        "latestSeq": guard.seq,
        "records": grouped
    })))
}

async fn lan_put_blob(
    State(state): State<Arc<Mutex<LanSyncState>>>,
    headers: HeaderMap,
    axum::extract::Path(sha): axum::extract::Path<String>,
    Json(body): Json<BlobBody>,
) -> Result<Json<serde_json::Value>, StatusCode> {
    let mut guard = state.lock().map_err(|_| StatusCode::INTERNAL_SERVER_ERROR)?;
    check_token(&headers, &guard.pairing_token)?;
    let remote_path = format!("lan/{}", sha);
    guard.blobs.insert(remote_path.clone(), body.data);
    Ok(Json(serde_json::json!({ "remotePath": remote_path })))
}

#[tauri::command]
fn get_lan_sync_info(state: tauri::State<'_, Arc<Mutex<LanSyncState>>>) -> LanInfo {
    let ip = local_ip_address::local_ip()
        .map(|a| a.to_string())
        .unwrap_or_else(|_| "127.0.0.1".to_string());
    let token = state
        .lock()
        .map(|g| g.pairing_token.clone())
        .unwrap_or_default();
    LanInfo {
        lan_url: format!("http://{}:14920", ip),
        pairing_token: token,
    }
}

#[cfg_attr(mobile, tauri::mobile_entry_point)]
pub fn run() {
    let lan_state = Arc::new(Mutex::new(LanSyncState {
        pairing_token: "bca-local-sync-token".to_string(),
        ..Default::default()
    }));

    let server_state = lan_state.clone();
    std::thread::spawn(move || {
        let rt = tokio::runtime::Runtime::new().expect("tokio runtime");
        rt.block_on(async move {
            let app = Router::new()
                .route("/api/sync/push", post(lan_push))
                .route("/api/sync/pull", get(lan_pull))
                .route("/api/sync/blob/:sha", put(lan_put_blob))
                .layer(CorsLayer::permissive())
                .with_state(server_state);
            if let Ok(listener) = tokio::net::TcpListener::bind("0.0.0.0:14920").await {
                let _ = axum::serve(listener, app).await;
            }
        });
    });

    tauri::Builder::default()
        .plugin(tauri_plugin_sql::Builder::default().build())
        .plugin(tauri_plugin_fs::init())
        .plugin(tauri_plugin_dialog::init())
        .manage(lan_state)
        .invoke_handler(tauri::generate_handler![get_lan_sync_info])
        .run(tauri::generate_context!())
        .expect("error while running BCA Command Center");
}
