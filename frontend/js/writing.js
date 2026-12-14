const studentId = localStorage.getItem("student_id");
if (!studentId) {
    window.location.href = "/";
}

const taskType = new URLSearchParams(window.location.search).get("task");

async function loadTask() {
    const response = await fetch("/writing/" + taskType);
    if (!response.ok) {
        document.getElementById("title").textContent = "Задание не найдено";
        return;
    }
    const task = await response.json();
    document.getElementById("title").textContent = "Writing Task " + taskType + ": " + task.title;
    document.getElementById("prompt").textContent = task.prompt;

    if (task.chart_data) {
        drawChart(task.chart_data);
    }
}

function drawChart(chart) {
    const datasets = [];
    for (const s of chart.series) {
        datasets.push({ label: s.name, data: s.values });
    }

    new Chart(document.getElementById("chart"), {
        type: chart.chart_type,
        data: { labels: chart.labels, datasets: datasets },
        options: {
            scales: {
                x: { title: { display: true, text: chart.x_label } },
                y: { title: { display: true, text: chart.y_label } },
            },
        },
    });
    document.getElementById("chart-box").hidden = false;
}

function countWords() {
    const text = document.getElementById("essay").value.trim();
    let words = 0;
    if (text !== "") {
        words = text.split(/\s+/).length;
    }
    document.getElementById("word-count").textContent = "Слов: " + words;
}

async function checkEssay() {
    const button = document.getElementById("check-button");
    button.disabled = true;
    button.textContent = "ИИ проверяет эссе...";

    const response = await fetch("/writing/" + taskType + "/check", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
            student_id: Number(studentId),
            essay_text: document.getElementById("essay").value,
        }),
    });
    const data = await response.json();

    button.disabled = false;
    button.textContent = "Проверить";

    if (!response.ok) {
        document.getElementById("result").innerHTML = `<p class="error">${data.detail}</p>`;
        return;
    }

    const f = data.feedback;
    let html = `<h2>Общий балл: ${f.overall}</h2>`;

    if (data.word_count < data.min_words) {
        html += `<p class="error">Слов ${data.word_count}, а нужно минимум ${data.min_words}. На экзамене за это снижают балл.</p>`;
    }

    html += `<table>
        <tr><th>Критерий</th><th>Балл</th></tr>
        <tr><td>Task Achievement / Response</td><td>${f.task_score}</td></tr>
        <tr><td>Coherence and Cohesion</td><td>${f.coherence}</td></tr>
        <tr><td>Lexical Resource</td><td>${f.vocabulary}</td></tr>
        <tr><td>Grammatical Range and Accuracy</td><td>${f.grammar}</td></tr>
    </table>`;

    html += "<h2>Ошибки</h2>";
    for (const m of f.mistakes) {
        html += `<div class="mistake">
            <b>Было:</b> ${m.original}<br>
            <b>Правильно:</b> ${m.correction}<br>
            ${m.explanation}
        </div>`;
    }

    html += `<h2>Совет</h2><p>${f.advice}</p>`;
    document.getElementById("result").innerHTML = html;
}

loadTask();