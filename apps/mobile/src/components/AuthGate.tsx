import React, { useState } from 'react';
import {
  Image,
  KeyboardAvoidingView,
  Platform,
  Pressable,
  ScrollView,
  StyleSheet,
  Text,
  TextInput,
  View,
} from 'react-native';
import { useSafeAreaInsets } from 'react-native-safe-area-context';
import { Ionicons } from '@expo/vector-icons';
import {
  PrimaryButton,
  SegmentedControl,
  StatusBadge,
  SurfaceCard,
  sharedStyles,
} from './Primitives';
import { COLORS, RADIUS } from '../theme/tokens';
import { hapticLight, hapticSuccess } from '../utils/haptics';

interface Props {
  defaultBatch: string;
  authBusy: boolean;
  authError: string | null;
  isOnline: boolean;
  onSignIn: (email: string, password: string) => Promise<boolean>;
  onSignUp: (
    email: string,
    password: string,
    displayName: string,
    batch: string,
  ) => Promise<boolean>;
  onSendReset: (email: string) => Promise<boolean>;
}

const BATCHES = ['B1', 'B2', 'B3', 'B4', 'B5', 'B6'];

export function AuthGate({
  defaultBatch,
  authBusy,
  authError,
  isOnline,
  onSignIn,
  onSignUp,
  onSendReset,
}: Props) {
  const insets = useSafeAreaInsets();
  const [mode, setMode] = useState<'signup' | 'signin'>('signup');
  const [displayName, setDisplayName] = useState('');
  const [batch, setBatch] = useState(
    BATCHES.includes(defaultBatch) ? defaultBatch : 'B1',
  );
  const [email, setEmail] = useState('');
  const [password, setPassword] = useState('');
  const [resetSent, setResetSent] = useState(false);

  const handleSubmit = async () => {
    setResetSent(false);
    if (!email.trim() || !password) return;
    if (mode === 'signup') {
      if (!displayName.trim()) return;
      const ok = await onSignUp(email.trim(), password, displayName.trim(), batch);
      if (ok) hapticSuccess();
    } else {
      const ok = await onSignIn(email.trim(), password);
      if (ok) hapticSuccess();
    }
  };

  return (
    <KeyboardAvoidingView
      style={[styles.root, { paddingTop: insets.top }]}
      behavior={Platform.OS === 'ios' ? 'padding' : undefined}
    >
      <ScrollView
        contentContainerStyle={[
          styles.content,
          { paddingBottom: Math.max(insets.bottom + 24, 32) },
        ]}
        keyboardShouldPersistTaps="handled"
        showsVerticalScrollIndicator={false}
      >
        {/* Warm Editorial Brand Header */}
        <View style={styles.hero}>
          <View style={styles.logoFrame}>
            <Image
              source={require('../../assets/brand-logo.png')}
              style={styles.logo}
              resizeMode="contain"
            />
          </View>
          <Text style={styles.brandTitle}>ACCI OS</Text>
          <Text style={styles.brandSub}>
            MES Abasaheb Garware College • FY BCA (Science)
          </Text>
          <View style={{ marginTop: 10 }}>
            <StatusBadge
              label={isOnline ? 'Private Cloud Sync Ready' : 'Connect Briefly to Sign In'}
              tone={isOnline ? 'moss' : 'ochre'}
            />
          </View>
        </View>

        {/* Mandatory Auth Card (No Guest Skip) */}
        <SurfaceCard style={{ gap: 14 }}>
          <View style={{ gap: 4 }}>
            <Text style={styles.cardHeading}>
              {mode === 'signup'
                ? 'Create Your Student Account'
                : 'Sign In to Your Account'}
            </Text>
            <Text style={styles.cardSub}>
              {mode === 'signup'
                ? 'Register once so your Batch, notes, marks, P.E. sessions & mocks stay permanently linked across phone and PC.'
                : 'Sign in with your registered email to restore your batch and synced progress.'}
            </Text>
          </View>

          <SegmentedControl
            value={mode}
            onChange={(v) => {
              hapticLight();
              setMode(v);
              setResetSent(false);
            }}
            options={[
              { value: 'signup', label: 'Create Account' },
              { value: 'signin', label: 'Sign In' },
            ]}
          />

          {mode === 'signup' && (
            <>
              <View style={styles.field}>
                <Text style={sharedStyles.eyebrow}>Full Name</Text>
                <TextInput
                  value={displayName}
                  onChangeText={setDisplayName}
                  placeholder="e.g. Rohan Deshmukh"
                  placeholderTextColor={COLORS.inkSubtle}
                  style={sharedStyles.input}
                />
              </View>

              <View style={styles.field}>
                <Text style={sharedStyles.eyebrow}>
                  Practical Batch (Synced Across Devices)
                </Text>
                <View style={styles.batchRow}>
                  {BATCHES.map((b) => {
                    const active = batch === b;
                    return (
                      <Pressable
                        key={b}
                        onPress={() => {
                          hapticLight();
                          setBatch(b);
                        }}
                        style={[styles.batchChip, active && styles.batchChipActive]}
                      >
                        <Text
                          style={[
                            styles.batchText,
                            active && styles.batchTextActive,
                          ]}
                        >
                          {b}
                        </Text>
                      </Pressable>
                    );
                  })}
                </View>
              </View>
            </>
          )}

          <View style={styles.field}>
            <Text style={sharedStyles.eyebrow}>Email Address</Text>
            <TextInput
              value={email}
              onChangeText={setEmail}
              placeholder="student@email.com"
              placeholderTextColor={COLORS.inkSubtle}
              autoCapitalize="none"
              keyboardType="email-address"
              style={sharedStyles.input}
            />
          </View>

          <View style={styles.field}>
            <View style={styles.pwdHeader}>
              <Text style={sharedStyles.eyebrow}>Password</Text>
              {mode === 'signin' && (
                <Pressable
                  onPress={async () => {
                    if (!email.trim()) return;
                    const ok = await onSendReset(email.trim());
                    if (ok) setResetSent(true);
                  }}
                >
                  <Text style={styles.linkText}>Forgot password?</Text>
                </Pressable>
              )}
            </View>
            <TextInput
              value={password}
              onChangeText={setPassword}
              placeholder="Minimum 6 characters"
              placeholderTextColor={COLORS.inkSubtle}
              secureTextEntry
              style={sharedStyles.input}
            />
          </View>

          {!isOnline && (
            <View style={styles.warnBox}>
              <Text style={styles.warnText}>
                First-time sign-in requires a brief internet connection. After signing in once, ACCI OS works 100% offline in class.
              </Text>
            </View>
          )}

          {authError ? (
            <View style={styles.errorBox}>
              <Text style={styles.errorText}>{authError}</Text>
            </View>
          ) : null}

          {resetSent ? (
            <View style={styles.successBox}>
              <Text style={styles.successText}>
                Password reset email sent to {email}. Check your inbox.
              </Text>
            </View>
          ) : null}

          <PrimaryButton
            label={
              authBusy
                ? 'Please wait...'
                : mode === 'signup'
                  ? 'Create Account & Enter'
                  : 'Sign In & Sync'
            }
            disabled={
              authBusy ||
              !email.trim() ||
              password.length < 6 ||
              (mode === 'signup' && !displayName.trim())
            }
            variant="moss"
            icon={
              <Ionicons
                name={mode === 'signup' ? 'person-add-outline' : 'mail-outline'}
                size={16}
                color="#FFFFFF"
              />
            }
            onPress={() => void handleSubmit()}
          />
        </SurfaceCard>

        {/* Compact Offline-First Trust Note */}
        <View style={styles.footerPoints}>
          <View style={styles.pointRow}>
            <Ionicons name="shield-checkmark-outline" size={15} color={COLORS.moss} />
            <Text style={styles.pointText}>
              Sign in once — works offline in college classrooms afterward.
            </Text>
          </View>
          <View style={styles.pointRow}>
            <Ionicons name="sync-outline" size={15} color={COLORS.moss} />
            <Text style={styles.pointText}>
              Keeps your Batch, notes, marks & P.E. identical on Android & Windows.
            </Text>
          </View>
        </View>
      </ScrollView>
    </KeyboardAvoidingView>
  );
}

const styles = StyleSheet.create({
  root: {
    flex: 1,
    backgroundColor: COLORS.canvas,
  },
  content: {
    paddingHorizontal: 18,
    paddingTop: 22,
    gap: 18,
  },
  hero: {
    alignItems: 'center',
  },
  logoFrame: {
    width: 68,
    height: 68,
    borderRadius: 20,
    backgroundColor: COLORS.surface,
    borderWidth: 1,
    borderColor: COLORS.border,
    padding: 10,
    alignItems: 'center',
    justifyContent: 'center',
    marginBottom: 10,
  },
  logo: {
    width: '100%',
    height: '100%',
  },
  brandTitle: {
    fontSize: 22,
    fontWeight: '800',
    color: COLORS.ink,
    letterSpacing: -0.3,
  },
  brandSub: {
    marginTop: 3,
    fontSize: 12,
    color: COLORS.inkMuted,
    textAlign: 'center',
  },
  cardHeading: {
    fontSize: 16,
    fontWeight: '800',
    color: COLORS.ink,
  },
  cardSub: {
    fontSize: 12,
    lineHeight: 17,
    color: COLORS.inkSecondary,
  },
  field: {
    gap: 6,
  },
  pwdHeader: {
    flexDirection: 'row',
    justifyContent: 'space-between',
    alignItems: 'center',
  },
  linkText: {
    fontSize: 11.5,
    fontWeight: '700',
    color: COLORS.moss,
  },
  batchRow: {
    flexDirection: 'row',
    gap: 6,
  },
  batchChip: {
    flex: 1,
    height: 36,
    borderRadius: RADIUS.sm,
    borderWidth: 1,
    borderColor: COLORS.border,
    backgroundColor: COLORS.subtleSurface,
    alignItems: 'center',
    justifyContent: 'center',
  },
  batchChipActive: {
    backgroundColor: COLORS.moss,
    borderColor: COLORS.moss,
  },
  batchText: {
    fontSize: 12,
    fontWeight: '700',
    color: COLORS.inkSecondary,
  },
  batchTextActive: {
    color: '#FFFFFF',
  },
  errorBox: {
    padding: 10,
    borderRadius: RADIUS.sm,
    borderWidth: 1,
    borderColor: COLORS.brickBorder,
    backgroundColor: COLORS.brickBg,
  },
  errorText: { fontSize: 12, color: COLORS.brick },
  successBox: {
    padding: 10,
    borderRadius: RADIUS.sm,
    borderWidth: 1,
    borderColor: COLORS.mossBorder,
    backgroundColor: COLORS.mossBg,
  },
  successText: { fontSize: 12, color: COLORS.moss },
  warnBox: {
    padding: 10,
    borderRadius: RADIUS.sm,
    borderWidth: 1,
    borderColor: COLORS.ochreBorder,
    backgroundColor: COLORS.ochreBg,
  },
  warnText: { fontSize: 12, color: COLORS.ochre, lineHeight: 17 },
  footerPoints: {
    gap: 8,
    paddingHorizontal: 6,
  },
  pointRow: {
    flexDirection: 'row',
    alignItems: 'center',
    gap: 8,
  },
  pointText: {
    flex: 1,
    fontSize: 11.5,
    color: COLORS.inkMuted,
    lineHeight: 16,
  },
});
