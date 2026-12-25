const FACE_URL = '/assets/face-api/';
let faceReady = null;
function loadFace(){
  return faceReady || (faceReady = new Promise((ok, no) => {
    const s = document.createElement('script');
    s.src = FACE_URL + 'dist/face-api.js'; s.onload = ok; s.onerror = no; document.head.appendChild(s);
  }).then(() => Promise.all(['tinyFaceDetector', 'faceLandmark68Net', 'faceRecognitionNet']
      .map(n => faceapi.nets[n].loadFromUri(FACE_URL + 'model/'))))
    .catch(e => { faceReady = null; throw e; }));
}
async function readFaces(video){
  return faceapi.detectAllFaces(video, new faceapi.TinyFaceDetectorOptions({inputSize: 416, scoreThreshold: 0.4}))
    .withFaceLandmarks().withFaceDescriptors();
}
