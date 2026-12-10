const studentId = localStorage.getItem("student_id");
if (!studentId) {
    window.location.href = "/";
}
document.getElementById("name").textContent = localStorage.getItem("name");

async function loadStats() {
    const response = await fetch("/stats/" + studentId);
    const stats = await response.json();
    const table = document.getElementById("stats");

    for (const s of stats) {
        table.innerHTML += `<tr>
            <td>${s[0]}</td>
            <td>${s[1]}</td>
            <td>${s[2]}</td>
            <td>${s[3]}</td>
        </tr>`;
    }

    if (stats.length > 0) {
        document.getElementById("weakest").textContent =
            "Самый слабый раздел: " + stats[0][0] + ". Удели ему больше времени.";
    }
}

loadStats();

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