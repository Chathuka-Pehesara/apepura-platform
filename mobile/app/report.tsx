import { useState } from "react";
import { Pressable, SafeAreaView, StyleSheet, Text, TextInput } from "react-native";
import * as Location from "expo-location";

export default function MobileReportScreen() {
  const [coords, setCoords] = useState<{ lat: number; lng: number }>({
    lat: 6.9271,
    lng: 79.8612,
  });
  const [locationSource, setLocationSource] = useState<"GPS" | "MANUAL_PIN">("MANUAL_PIN");
  const [description, setDescription] = useState("");
  const [status, setStatus] = useState<string | null>(null);

  async function detectGps() {
    const perm = await Location.requestForegroundPermissionsAsync();
    if (perm.status !== "granted") {
      setLocationSource("MANUAL_PIN");
      setStatus("GPS permission denied; using manual pin fallback.");
      return;
    }
    const pos = await Location.getCurrentPositionAsync({});
    setCoords({ lat: pos.coords.latitude, lng: pos.coords.longitude });
    setLocationSource("GPS");
    setStatus("GPS locked.");
  }

  return (
    <SafeAreaView style={styles.container}>
      <Text style={styles.title}>60s Road Hazard Report</Text>
      <Pressable style={styles.btn} onPress={detectGps}>
        <Text style={styles.btnText}>Use Current GPS ({locationSource})</Text>
      </Pressable>
      <Text>
        Pin: {coords.lat.toFixed(4)}, {coords.lng.toFixed(4)}
      </Text>
      <TextInput
        style={styles.input}
        placeholder="Describe hazard (Sinhala / Tamil / English)..."
        value={description}
        onChangeText={setDescription}
        multiline
      />
      {status && <Text>{status}</Text>}
    </SafeAreaView>
  );
}

const styles = StyleSheet.create({
  container: { flex: 1, padding: 20, gap: 12, backgroundColor: "#fff" },
  title: { fontSize: 20, fontWeight: "700" },
  btn: { backgroundColor: "#0f766e", padding: 12, borderRadius: 8, alignItems: "center" },
  btnText: { color: "#fff", fontWeight: "600" },
  input: { borderWidth: 1, borderColor: "#cbd5e1", borderRadius: 8, padding: 10, minHeight: 90 },
});
