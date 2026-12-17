import { useEffect, useRef, useState } from "react";
import { Animated, Pressable, SafeAreaView, StyleSheet, Text, View } from "react-native";
import { Link } from "expo-router";
import { MOBILE_STRINGS, type MobileLocale } from "../src/i18n";
import { MOBILE_THEME } from "../src/theme";

export default function MobileHomeScreen() {
  const [locale, setLocale] = useState<MobileLocale>("en");
  const fadeAnim = useRef(new Animated.Value(0)).current;
  const slideAnim = useRef(new Animated.Value(14)).current;
  const t = MOBILE_STRINGS[locale];

  useEffect(() => {
    Animated.parallel([
      Animated.timing(fadeAnim, { toValue: 1, duration: 420, useNativeDriver: true }),
      Animated.spring(slideAnim, { toValue: 0, tension: 60, friction: 9, useNativeDriver: true }),
    ]).start();
  }, [fadeAnim, slideAnim]);

  return (
    <SafeAreaView style={styles.container}>
      <Animated.View
        style={[styles.heroCard, { opacity: fadeAnim, transform: [{ translateY: slideAnim }] }]}
      >
        <Text style={styles.heading}>{t.title}</Text>
        <View style={styles.langRow}>
          {(["en", "si", "ta"] as MobileLocale[]).map((code) => (
            <Pressable
              key={code}
              onPress={() => setLocale(code)}
              style={[styles.langBtn, locale === code && styles.langBtnActive]}
            >
              <Text style={styles.langText}>{code.toUpperCase()}</Text>
            </Pressable>
          ))}
        </View>

        <Link href="/report" asChild>
          <Pressable style={({ pressed }) => [styles.primaryBtn, pressed && { opacity: 0.85 }]}>
            <Text style={styles.primaryBtnText}>{t.reportBtn}</Text>
          </Pressable>
        </Link>

        <Link href="/my-reports" asChild>
          <Pressable style={({ pressed }) => [styles.secondaryBtn, pressed && { opacity: 0.8 }]}>
            <Text style={styles.secondaryBtnText}>{t.myReports}</Text>
          </Pressable>
        </Link>
      </Animated.View>
    </SafeAreaView>
  );
}

const styles = StyleSheet.create({
  container: { flex: 1, padding: 20, backgroundColor: MOBILE_THEME.colors.bg },
  heroCard: {
    backgroundColor: MOBILE_THEME.colors.surface,
    borderRadius: MOBILE_THEME.radius.lg,
    padding: 20,
    gap: 16,
    borderWidth: 1,
    borderColor: MOBILE_THEME.colors.border,
  },
  heading: { fontSize: 24, fontWeight: "700", color: MOBILE_THEME.colors.text },
  langRow: { flexDirection: "row", gap: 8 },
  langBtn: {
    paddingVertical: 6,
    paddingHorizontal: 14,
    borderWidth: 1,
    borderColor: MOBILE_THEME.colors.border,
    borderRadius: MOBILE_THEME.radius.sm,
  },
  langBtnActive: {
    backgroundColor: MOBILE_THEME.colors.activePill,
    borderColor: MOBILE_THEME.colors.primary,
  },
  langText: { fontWeight: "600", color: MOBILE_THEME.colors.text },
  primaryBtn: {
    backgroundColor: MOBILE_THEME.colors.primary,
    padding: 15,
    borderRadius: MOBILE_THEME.radius.md,
    alignItems: "center",
  },
  primaryBtnText: { color: "#fff", fontWeight: "700", fontSize: 16 },
  secondaryBtn: {
    backgroundColor: "#f1f5f9",
    padding: 13,
    borderRadius: MOBILE_THEME.radius.md,
    alignItems: "center",
  },
  secondaryBtnText: { color: MOBILE_THEME.colors.text, fontWeight: "600", fontSize: 15 },
});
