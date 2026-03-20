async function loadNotes() {
    let query = document.getElementById("searchInput").value;

    let res = await fetch(`/notes?q=${query}`);
    let notes = await res.json();

    let grid = document.getElementById("notesGrid");
    let emptyMsg = document.getElementById("emptyMsg");

    grid.innerHTML = "";

    if (notes.length === 0) {
        emptyMsg.style.display = "block";
    } else {
        emptyMsg.style.display = "none";
    }

    notes.forEach(note => {
        let card = document.createElement("div");
        card.className = "note-card";

        let content = note.content.replace(
            new RegExp(query, "gi"),
            match => `<mark>${match}</mark>`
        );

        card.innerHTML = `
            <div class="note-content">${content}</div>

            <div class="actions">
                <button onclick="editNote(${note.id}, '${note.content}')">✏️</button>
                <button onclick="deleteNote(${note.id})">❌</button>
            </div>
        `;

        grid.appendChild(card);
    });
}

async function addNote() {
    let input = document.getElementById("noteInput");

    if (input.value.trim() === "") return;

    await fetch("/add", {
        method: "POST",
        headers: {"Content-Type": "application/json"},
        body: JSON.stringify({content: input.value})
    });

    input.value = "";
    loadNotes();
}

async function deleteNote(id) {
    await fetch(`/delete/${id}`, { method: "DELETE" });
    loadNotes();
}

function editNote(id, oldText) {
    let newText = prompt("Edit note:", oldText);

    if (!newText) return;

    fetch(`/update/${id}`, {
        method: "PUT",
        headers: {"Content-Type": "application/json"},
        body: JSON.stringify({content: newText})
    }).then(() => loadNotes());
}

/* 🔥 ADD SAMPLE NOTES (AUTO LOAD FIRST TIME) */
async function addSampleNotes() {
    let res = await fetch("/notes");
    let notes = await res.json();

    if (notes.length === 0) {
        let samples = [
            "Complete DSA practice daily",
            "Build a strong resume",
            "Revise DBMS and OS concepts",
            "Prepare for interview questions",
            "Stay consistent and focused 💪"
        ];

        for (let note of samples) {
            await fetch("/add", {
                method: "POST",
                headers: {"Content-Type": "application/json"},
                body: JSON.stringify({content: note})
            });
        }
    }
}

// Load everything
addSampleNotes().then(loadNotes);