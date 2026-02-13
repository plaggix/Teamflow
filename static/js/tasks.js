import { db } from "/static/firebase/config.js";
import { collection, addDoc, updateDoc, deleteDoc, doc, getDocs, query, where } from "https://www.gstatic.com/firebasejs/9.0.0/firebase-firestore.js";

// Créer un projet
export async function createProject(name) {
  await addDoc(collection(db, "projects"), {
    name: name,
    created_at: new Date()
  });
}

// Charger tous les projets
export async function loadAndDisplayProjects() {
  const querySnapshot = await getDocs(collection(db, "projects"));
  const container = document.getElementById('projects-list');
  container.innerHTML = '';
  querySnapshot.forEach((docSnap) => {
    const data = docSnap.data();
    const col = document.createElement('div');
    col.className = 'col-md-4 mb-3';
    col.innerHTML = `
      <div class="card">
        <div class="card-body">
          <h5 class="card-title">${data.name}</h5>
          <a href="/tasks/projects/${docSnap.id}/" class="btn btn-primary">Voir</a>
        </div>
      </div>
    `;
    container.appendChild(col);
  });
}

// Créer une tâche
export async function createTask(projectId, title, description) {
  await addDoc(collection(db, "tasks"), {
    project_id: projectId,
    title: title,
    description: description,
    status: "todo",
    created_at: new Date()
  });
}

// Mettre à jour le statut
export async function updateTaskStatus(taskId, newStatus) {
  const taskRef = doc(db, "tasks", taskId);
  await updateDoc(taskRef, { status: newStatus });
}

// Supprimer une tâche
export async function deleteTask(taskId) {
  const taskRef = doc(db, "tasks", taskId);
  await deleteDoc(taskRef);
}

// Charger les tâches
export async function loadTasks(projectId) {
  const q = query(collection(db, "tasks"), where("project_id", "==", projectId));
  const querySnapshot = await getDocs(q);
  const tasks = [];
  querySnapshot.forEach((docSnap) => {
    tasks.push({ id: docSnap.id, ...docSnap.data() });
  });
  return tasks;
}

// Ajouter un membre à une tâche
export async function addMemberToTask(taskId, email) {
  const taskRef = doc(db, "tasks", taskId);
  await updateDoc(taskRef, {
    members: firebase.firestore.FieldValue.arrayUnion(email)
  });
}

// Ajouter un commentaire à une tâche
export async function addCommentToTask(taskId, text) {
  await addDoc(collection(db, "tasks", taskId, "comments"), {
    text: text,
    created_at: new Date()
  });
}

// Initialisation Kanban
export async function initKanban(projectId) {
  const tasks = await loadTasks(projectId);
  tasks.forEach(task => {
    const taskEl = document.createElement('div');
    taskEl.className = 'task-card card mb-2 p-2';
    taskEl.dataset.id = task.id;
   taskEl.innerHTML = `
  <div>${task.title}</div>
  <button class="btn btn-sm btn-danger" onclick="deleteTaskHandler('${task.id}')">Supprimer</button>
  <button class="btn btn-sm btn-secondary" onclick="addMemberPrompt('${task.id}')">Ajouter membre</button>
  <button class="btn btn-sm btn-info" onclick="addCommentPrompt('${task.id}')">Commenter</button>
`;
    document.querySelector(`[data-status="${task.status}"]`).appendChild(taskEl);
  });
  initDragAndDrop(projectId);
}

function initDragAndDrop(projectId) {
  document.querySelectorAll('.task-card').forEach(card => {
    card.draggable = true;
    card.ondragstart = (e) => {
      e.dataTransfer.setData("text/plain", card.dataset.id);
    };
  });

  document.querySelectorAll('.kanban-column').forEach(col => {
    col.ondragover = (e) => e.preventDefault();
    col.ondrop = async (e) => {
      e.preventDefault();
      const taskId = e.dataTransfer.getData("text/plain");
      const newStatus = col.dataset.status;
      await updateTaskStatus(taskId, newStatus);
      location.reload();
    };
  })
}
