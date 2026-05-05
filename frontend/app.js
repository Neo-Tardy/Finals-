const API = "http://127.0.0.1:8000/api";

// ===================== AUTH =====================
window.onload = function () {
    const token = localStorage.getItem("access_token");

    if (!token) {
        window.location.href = "login.html";
        return;
    }

    loadBooks();
};

// ===================== READ =====================
async function loadBooks() {
    const token = localStorage.getItem("access_token");

    const res = await fetch(`${API}/books/`, {
        headers: {
            "Authorization": "Bearer " + token
        }
    });

    const data = await res.json();
    const books = data.results || data;

    const list = document.getElementById("list");
    list.innerHTML = "";

    books.forEach(b => {
        const li = document.createElement("li");

        li.innerHTML = `
            <b>${b.title}</b> - ${b.author} (${b.available_copies})

            <button class="edit" onclick="editBook(${b.id}, '${b.title}', '${b.author}', ${b.total_copies})">
                Edit
            </button>

            <button class="delete" onclick="deleteBook(${b.id})">
                Delete
            </button>
        `;

        list.appendChild(li);
    });
}

// ===================== CREATE / UPDATE =====================
async function saveBook() {
    const token = localStorage.getItem("access_token");

    const id = document.getElementById("bookId").value;
    const title = document.getElementById("title").value;
    const author = document.getElementById("author").value;
    const copies = document.getElementById("copies").value;

    const payload = {
        title,
        author,
        total_copies: copies,
        available_copies: copies
    };

    let url = `${API}/books/`;
    let method = "POST";

    if (id) {
        url = `${API}/books/${id}/`;
        method = "PUT";
    }

    const res = await fetch(url, {
        method: method,
        headers: {
            "Content-Type": "application/json",
            "Authorization": "Bearer " + token
        },
        body: JSON.stringify(payload)
    });

    if (res.ok) {
        alert("Saved!");
        clearForm();
        loadBooks();
    } else {
        alert("Error saving book");
    }
}

// ===================== EDIT =====================
function editBook(id, title, author, copies) {
    document.getElementById("bookId").value = id;
    document.getElementById("title").value = title;
    document.getElementById("author").value = author;
    document.getElementById("copies").value = copies;
}

// ===================== DELETE =====================
async function deleteBook(id) {
    const token = localStorage.getItem("access_token");

    if (!confirm("Delete this book?")) return;

    const res = await fetch(`${API}/books/${id}/`, {
        method: "DELETE",
        headers: {
            "Authorization": "Bearer " + token
        }
    });

    if (res.ok) {
        loadBooks();
    } else {
        alert("Delete failed");
    }
}

// ===================== CLEAR FORM =====================
function clearForm() {
    document.getElementById("bookId").value = "";
    document.getElementById("title").value = "";
    document.getElementById("author").value = "";
    document.getElementById("copies").value = "";
}

// ===================== LOGOUT =====================
function logout() {
    localStorage.clear();
    window.location.href = "login.html";
}