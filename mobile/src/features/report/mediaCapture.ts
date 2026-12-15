import * as ImageManipulator from "expo-image-manipulator";

export const MAX_MOBILE_IMAGE_WIDTH = 1280;
export const MAX_VOICE_DURATION_MS = 60_000;

/**
 * Resize and compress captured photo to <= 500 KB JPEG (NFR-005, ADR-010).
 */
export async function compressCapturedPhoto(uri: string): Promise<string> {
  const result = await ImageManipulator.manipulateAsync(
    uri,
    [{ resize: { width: MAX_MOBILE_IMAGE_WIDTH } }],
    { compress: 0.72, format: ImageManipulator.SaveFormat.JPEG }
  );
  return result.uri;
}
