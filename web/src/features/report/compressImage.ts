/**
 * Client-side image compression targeting <= 500 KB (NFR-005, ADR-010).
 * Re-encoding via Canvas also strips EXIF metadata before upload.
 */
export async function compressImageToWebpOrJpeg(
  file: File,
  maxWidth = 1280,
  maxBytes = 500 * 1024
): Promise<Blob> {
  const bitmap = await createImageBitmap(file);
  const scale = Math.min(1, maxWidth / bitmap.width);
  const width = Math.round(bitmap.width * scale);
  const height = Math.round(bitmap.height * scale);

  const canvas = document.createElement("canvas");
  canvas.width = width;
  canvas.height = height;
  const ctx = canvas.getContext("2d");
  if (!ctx) {
    return file;
  }
  ctx.drawImage(bitmap, 0, 0, width, height);

  let quality = 0.82;
  let blob = await new Promise<Blob | null>((resolve) =>
    canvas.toBlob(resolve, "image/jpeg", quality)
  );
  while (blob && blob.size > maxBytes && quality > 0.35) {
    quality -= 0.12;
    blob = await new Promise<Blob | null>((resolve) =>
      canvas.toBlob(resolve, "image/jpeg", quality)
    );
  }
  return blob ?? file;
}
