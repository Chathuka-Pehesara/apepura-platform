import { useState } from "react";
import { Pressable, SafeAreaView, StyleSheet, Text } from "react-native";

export default function MobileMyReportsScreen() {
  const [notice, setNotice] = useState<string | null>(null);

  return (
    <SafeAreaView style={styles.container}>
      <Text style={styles.title}>My Reports &amp; Privacy</Text>
      <Text style={styles.subtitle}>
        Your phone number and exact home location are never shared publicly.
      </Text>
      <Pressable
        style={styles.btn}
        onPress={() => setNotice("PDPA export/erasure requires active session.")}
      >
        <Text style={styles.btnText}>Request PDPA Data Export / Erasure</Text>
      </Pressable>
      {notice && <Text>{notice}</Text>}
    </SafeAreaView>
  );
}

const styles = StyleSheet.create({
  container: { flex: 1, padding: 20, gap: 12, backgroundColor: "#fff" },
  title: { fontSize: 20, fontWeight: "700" },
  subtitle: { color: "#475569" },
  btn: { backgroundColor: "#334155", padding: 12, borderRadius: 8, alignItems: "center" },
  btnText: { color: "#fff", fontWeight: "600" },
});
