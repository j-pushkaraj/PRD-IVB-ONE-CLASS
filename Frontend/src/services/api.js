// Central place for all backend API calls

const API_BASE_URL = 'http://localhost:8000';

/* -------------------- TRAINING APIs -------------------- */

/**
 * Upload training images
 * @param {File[]} files
 */
export async function uploadTrainingImages(files) {
  const formData = new FormData();

  files.forEach((file) => {
    formData.append('files', file);
  });

  const res = await fetch(`${API_BASE_URL}/upload_train`, {
    method: 'POST',
    body: formData
  });

  const data = await res.json();

  if (!res.ok) {
    throw new Error(data.error || 'Failed to upload training images');
  }

  return data;
}

/**
 * Trigger model training
 * @returns {{ threshold: number }}
 */
export async function trainModel() {
  const res = await fetch(`${API_BASE_URL}/train`, {
    method: 'POST'
  });

  const data = await res.json();

  if (!res.ok) {
    throw new Error(data.error || 'Model training failed');
  }

  return data;
}

/* -------------------- PREDICTION API -------------------- */

/**
 * Analyze a test image
 * @param {File} file
 */
export async function predictImage(file) {
  const formData = new FormData();
  formData.append('file', file);

  const res = await fetch(`${API_BASE_URL}/predict`, {
    method: 'POST',
    body: formData
  });

  const data = await res.json();

  if (!res.ok) {
    throw new Error(data.error || 'Prediction failed');
  }

  return {
    status: data.status, // GOOD / DEFECT
    score: data.score,
    threshold: data.threshold,
    originalImage: `${API_BASE_URL}${data.original_url}`,
    depthImage: `${API_BASE_URL}${data.depth_url}`,
    heatmap: `${API_BASE_URL}${data.heatmap_url}`,
    detectionImage: `${API_BASE_URL}${data.image_url}`
  };
}
