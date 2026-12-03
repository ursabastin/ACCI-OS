import { Platform } from 'react-native';
import AsyncStorage from '@react-native-async-storage/async-storage';
import { initializeApp, getApps, type FirebaseApp } from 'firebase/app';
import * as FirebaseAuthModule from 'firebase/auth';
import {
  createUserWithEmailAndPassword,
  getAuth,
  initializeAuth,
  onAuthStateChanged,
  sendPasswordResetEmail,
  signInWithEmailAndPassword,
  signOut,
  updateProfile,
  type Auth,
  type Persistence,
} from 'firebase/auth';
import { getFirestore, type Firestore } from 'firebase/firestore';
import {
  isFirebaseConfigured,
  loadUserProfile,
  saveUserProfile,
  type CloudAuthUser,
  type CloudUserProfile,
  type FirebaseAppConfig,
} from '@bca/core';

const firebaseConfig: FirebaseAppConfig = {
  apiKey: process.env.EXPO_PUBLIC_FIREBASE_API_KEY ?? '',
  authDomain: process.env.EXPO_PUBLIC_FIREBASE_AUTH_DOMAIN ?? '',
  projectId: process.env.EXPO_PUBLIC_FIREBASE_PROJECT_ID ?? '',
  storageBucket: process.env.EXPO_PUBLIC_FIREBASE_STORAGE_BUCKET ?? '',
  messagingSenderId: process.env.EXPO_PUBLIC_FIREBASE_MESSAGING_SENDER_ID ?? '',
  appId: process.env.EXPO_PUBLIC_FIREBASE_APP_ID ?? '',
};

let cachedApp: FirebaseApp | null = null;
let cachedAuth: Auth | null = null;
let cachedDb: Firestore | null = null;

export function isMobileCloudReady(): boolean {
  return isFirebaseConfigured(firebaseConfig);
}

function ensureFirebase(): { app: FirebaseApp; auth: Auth; db: Firestore } | null {
  if (!isMobileCloudReady()) return null;
  if (!cachedApp) {
    cachedApp = getApps()[0] ?? initializeApp(firebaseConfig);
    if (Platform.OS === 'web') {
      cachedAuth = getAuth(cachedApp);
    } else {
      try {
        const getRnPersistence = (
          FirebaseAuthModule as unknown as {
            getReactNativePersistence?: (storage: typeof AsyncStorage) => Persistence;
          }
        ).getReactNativePersistence;
        cachedAuth = getRnPersistence
          ? initializeAuth(cachedApp, { persistence: getRnPersistence(AsyncStorage) })
          : getAuth(cachedApp);
      } catch {
        cachedAuth = getAuth(cachedApp);
      }
    }
    cachedDb = getFirestore(cachedApp);
  }
  return { app: cachedApp, auth: cachedAuth!, db: cachedDb! };
}

export function getMobileFirestore(): Firestore | null {
  return ensureFirebase()?.db ?? null;
}

export function formatMobileAuthError(err: unknown): string {
  const code =
    typeof err === 'object' && err && 'code' in err ? String((err as { code: string }).code) : '';
  if (
    code.includes('invalid-credential') ||
    code.includes('wrong-password') ||
    code.includes('user-not-found')
  ) {
    return 'Incorrect email or password. Please try again.';
  }
  if (code.includes('email-already-in-use')) {
    return 'An account with this email already exists. Try signing in instead.';
  }
  if (code.includes('weak-password')) {
    return 'Please choose a password with at least 6 characters.';
  }
  if (code.includes('invalid-email')) {
    return 'Please enter a valid email address.';
  }
  if (code.includes('network-request-failed')) {
    return 'You appear to be offline. Connect to the internet to sign in.';
  }
  return err instanceof Error ? err.message : 'Unable to complete authentication.';
}

export function subscribeMobileAuth(cb: (user: CloudAuthUser | null) => void): () => void {
  const fb = ensureFirebase();
  if (!fb) {
    cb(null);
    return () => {};
  }
  return onAuthStateChanged(fb.auth, (u) => {
    if (!u) {
      cb(null);
    } else {
      cb({
        uid: u.uid,
        email: u.email ?? '',
        displayName: u.displayName || (u.email?.split('@')[0] ?? 'Student'),
      });
    }
  });
}

export async function mobileSignIn(email: string, password: string): Promise<CloudAuthUser> {
  const fb = ensureFirebase();
  if (!fb) throw new Error('Cloud sync is not yet activated in this build.');
  const cred = await signInWithEmailAndPassword(fb.auth, email.trim(), password);
  return {
    uid: cred.user.uid,
    email: cred.user.email ?? email.trim(),
    displayName: cred.user.displayName || email.trim().split('@')[0] || 'Student',
  };
}

export async function mobileSignUp(
  email: string,
  password: string,
  displayName: string,
  batch: string,
): Promise<CloudAuthUser> {
  const fb = ensureFirebase();
  if (!fb) throw new Error('Cloud sync is not yet activated in this build.');
  const cleanEmail = email.trim();
  const cleanName = displayName.trim() || cleanEmail.split('@')[0] || 'Student';
  const cred = await createUserWithEmailAndPassword(fb.auth, cleanEmail, password);
  await updateProfile(cred.user, { displayName: cleanName });
  await saveUserProfile(fb.db, cred.user.uid, {
    email: cleanEmail,
    displayName: cleanName,
    batch,
    platform: Platform.OS === 'ios' ? 'ios' : Platform.OS === 'web' ? 'web' : 'android',
  });
  return {
    uid: cred.user.uid,
    email: cleanEmail,
    displayName: cleanName,
  };
}

export async function mobileResetPassword(email: string): Promise<void> {
  const fb = ensureFirebase();
  if (!fb) throw new Error('Cloud sync is not yet activated in this build.');
  await sendPasswordResetEmail(fb.auth, email.trim());
}

export async function mobileSignOut(): Promise<void> {
  const fb = ensureFirebase();
  if (!fb) return;
  await signOut(fb.auth);
}

export async function fetchMobileUserProfile(uid: string): Promise<CloudUserProfile | null> {
  const fb = ensureFirebase();
  if (!fb) return null;
  try {
    return await loadUserProfile(fb.db, uid);
  } catch {
    return null;
  }
}

export async function updateMobileUserProfile(
  user: CloudAuthUser,
  patch: { displayName: string; batch: string },
): Promise<CloudUserProfile | null> {
  const fb = ensureFirebase();
  if (!fb) return null;
  const cleanName = patch.displayName.trim() || user.displayName || user.email.split('@')[0] || 'Student';
  if (fb.auth.currentUser && fb.auth.currentUser.displayName !== cleanName) {
    try {
      await updateProfile(fb.auth.currentUser, { displayName: cleanName });
    } catch {
      // ignore if offline
    }
  }
  return saveUserProfile(fb.db, user.uid, {
    email: user.email,
    displayName: cleanName,
    batch: patch.batch,
    platform: Platform.OS === 'ios' ? 'ios' : Platform.OS === 'web' ? 'web' : 'android',
  });
}
