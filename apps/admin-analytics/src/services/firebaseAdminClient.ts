import { initializeApp, getApps, type FirebaseApp } from 'firebase/app';
import {
  getAuth,
  onAuthStateChanged,
  signInWithEmailAndPassword,
  signOut,
  type Auth,
} from 'firebase/auth';
import { getFirestore, type Firestore } from 'firebase/firestore';
import {
  isFirebaseConfigured,
  type CloudAuthUser,
  type FirebaseAppConfig,
} from '@bca/core';

const env = (import.meta as unknown as { env?: Record<string, string | undefined> }).env ?? {};

const firebaseConfig: FirebaseAppConfig = {
  apiKey: env.VITE_FIREBASE_API_KEY ?? '',
  authDomain: env.VITE_FIREBASE_AUTH_DOMAIN ?? '',
  projectId: env.VITE_FIREBASE_PROJECT_ID ?? '',
  storageBucket: env.VITE_FIREBASE_STORAGE_BUCKET ?? '',
  messagingSenderId: env.VITE_FIREBASE_MESSAGING_SENDER_ID ?? '',
  appId: env.VITE_FIREBASE_APP_ID ?? '',
};

let cachedApp: FirebaseApp | null = null;
let cachedAuth: Auth | null = null;
let cachedDb: Firestore | null = null;

export function isAdminCloudReady(): boolean {
  return isFirebaseConfigured(firebaseConfig);
}

function ensureAdminFirebase(): { app: FirebaseApp; auth: Auth; db: Firestore } | null {
  if (!isAdminCloudReady()) return null;
  if (!cachedApp) {
    cachedApp = getApps()[0] ?? initializeApp(firebaseConfig);
    cachedAuth = getAuth(cachedApp);
    cachedDb = getFirestore(cachedApp);
  }
  return { app: cachedApp, auth: cachedAuth!, db: cachedDb! };
}

export function getAdminFirestore(): Firestore | null {
  return ensureAdminFirebase()?.db ?? null;
}

export function subscribeAdminAuth(cb: (user: CloudAuthUser | null) => void): () => void {
  const fb = ensureAdminFirebase();
  if (!fb) {
    cb(null);
    return () => {};
  }
  return onAuthStateChanged(fb.auth, (u) => {
    if (!u) cb(null);
    else {
      cb({
        uid: u.uid,
        email: u.email ?? '',
        displayName: u.displayName || (u.email?.split('@')[0] ?? 'Founder'),
      });
    }
  });
}

export async function adminSignIn(email: string, password: string): Promise<CloudAuthUser> {
  const fb = ensureAdminFirebase();
  if (!fb) throw new Error('Firebase credentials missing in apps/admin-analytics/.env');
  const cred = await signInWithEmailAndPassword(fb.auth, email.trim(), password);
  return {
    uid: cred.user.uid,
    email: cred.user.email ?? email.trim(),
    displayName: cred.user.displayName || email.trim().split('@')[0] || 'Founder',
  };
}

export async function adminSignOut(): Promise<void> {
  const fb = ensureAdminFirebase();
  if (!fb) return;
  await signOut(fb.auth);
}
