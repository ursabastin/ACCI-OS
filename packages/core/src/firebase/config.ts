export interface FirebaseAppConfig {
  apiKey: string;
  authDomain: string;
  projectId: string;
  storageBucket: string;
  messagingSenderId: string;
  appId: string;
}

export interface CloudAuthUser {
  uid: string;
  email: string;
  displayName: string;
}

export function isFirebaseConfigured(cfg: Partial<FirebaseAppConfig> | null | undefined): cfg is FirebaseAppConfig {
  if (!cfg) return false;
  return Boolean(
    cfg.apiKey?.trim() &&
      cfg.authDomain?.trim() &&
      cfg.projectId?.trim() &&
      cfg.appId?.trim(),
  );
}
