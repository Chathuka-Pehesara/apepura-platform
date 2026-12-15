import { useState } from "react";
import { Pressable, SafeAreaView, StyleSheet, Text, View } from "react-native";
import { Link } from "expo-router";
import { MOBILE_STRINGS, type MobileLocale } from "../src/i18n";

export default function MobileHomeScreen() {
  const [locale, setLocale] = useState<MobileLocale>("en");
  const t = MOBILE_STRINGS[locale];

  return (
    <SafeAreaView style={styles.container}>
      <Text style={styles.heading}>{t.title}</Text>
      <View style={styles.langRow}>
        {(["en", "si", "ta"] as MobileLocale[]).map((code) => (
          <Pressable
            key={code}
            onPress={() => setLocale(code)}
            style={[styles.langBtn, locale === code && styles.langBtnActive]}
          >
            <Text>{code.toUpperCase()}</Text>
          </Pressable>
        ))}
      </View>

      <Link href="/report" asChild>
        <Pressable style={styles.primaryBtn}>
          <Text style={styles.primaryBtnText}>{t.reportBtn}</Text>
        </Pressable>
      </Link>
    </SafeAreaView>
  );
}

const styles = StyleSheet.create({
  container: { flex: 1, padding: 20, gap: 16, backgroundColor: "#fff" },
  heading: { fontSize: 22, fontWeight: "700" },
  langRow: { flexDirection: "row", gap: 8 },
  langBtn: { paddingVertical: 6, paddingHorizontal: 12, borderWidth: 1, borderRadius: 6 },
  langBtnActive: { backgroundColor: "#e0e7ff" },
  primaryBtn: { backgroundColor: "#1d4ed8", padding: 14, borderRadius: 10, alignItems: "center" },
  primaryBtnText: { color: "#fff", fontWeight: "600", fontSize: 16 },
});
