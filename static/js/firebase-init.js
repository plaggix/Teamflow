const firebaseConfig = {
  apiKey: "AIzaSyCY_ddYBL3T8gswTdqD5JnB7O8i0RBkMrg",
  authDomain: "sig1-3ff9e.firebaseapp.com",
  projectId: "sig1-3ff9e",
  storageBucket: "sig1-3ff9e.firebasestorage.app",
  messagingSenderId: "781758026730",
  appId: "1:781758026730:web:e2a48e9873a1b6c6075893",
  measurementId: "G-T5V19CBRL0"
};


// Initialiser Firebase
firebase.initializeApp(firebaseConfig);
const auth = firebase.auth();
const db = firebase.firestore();
const storage = firebase.storage();