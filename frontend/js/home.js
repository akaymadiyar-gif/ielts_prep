const studentId = localStorage.getItem("student_id");
if (!studentId) {
    window.location.href = "/";
}
document.getElementById("name").textContent = localStorage.getItem("name");

async function loadResults() {
    const response = await fetch("/results/" + studentId);
    const results = await response.json();
    const table = document.getElementById("results");

    for (const r of results) {
        let correct = "—";
        if (r.correct !== null) {
            correct = r.correct + " / " + r.total;
        }
        table.innerHTML += `<tr>
            <td>${r.date.slice(0, 10)}</td>
            <td>${r.section}</td>
            <td>${correct}</td>
            <td>${r.band}</td>
        </tr>`;
    }
}

function logout() {
    localStorage.clear();
    window.location.href = "/";
}

loadResults();