const studentId = localStorage.getItem("student_id");
if (!studentId) {
    window.location.href = "/";
}

const section = new URLSearchParams(window.location.search).get("section");
let testId = null;
let questionCount = 0;

async function loadTest() {
    const response = await fetch("/tests/" + section);
    if (!response.ok) {
        document.getElementById("title").textContent = "Тест не найден";
        return;
    }
    const test = await response.json();
    testId = test.id;
    document.getElementById("title").textContent = section + ": " + test.title;

    if (section === "Listening") {
        const audio = document.getElementById("audio");
        audio.src = "/static/audio/" + test.audio_file;
        audio.hidden = false;
    } else {
        document.getElementById("text").textContent = test.text;
    }

    questionCount = test.questions.length;
    const box = document.getElementById("questions");
    for (let i = 0; i < questionCount; i++) {
        box.innerHTML += `<p>${i + 1}. ${test.questions[i]}</p><input id="answer-${i}">`;
    }
}

async function checkAnswers() {
    const answers = [];
    for (let i = 0; i < questionCount; i++) {
        answers.push(document.getElementById("answer-" + i).value);
    }

    const button = document.getElementById("check-button");
    button.disabled = true;
    button.textContent = "Проверяем...";

    const response = await fetch("/tests/" + section + "/check", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ student_id: Number(studentId), test_id: testId, answers: answers }),
    });
    const data = await response.json();

    button.disabled = false;
    button.textContent = "Проверить";

    if (!response.ok) {
        document.getElementById("result").innerHTML = `<p class="error">${data.detail}</p>`;
        return;
    }

    let html = `<h2>Результат: ${data.correct} из ${data.total}, балл ${data.band}</h2>`;
    if (data.mistakes.length === 0) {
        html += "<p>Ошибок нет, отлично!</p>";
    }
    for (const m of data.mistakes) {
        html += `<div class="mistake">
            <b>Вопрос ${m.number}</b><br>
            Твой ответ: ${m.student || "—"}<br>
            Правильный ответ: ${m.correct}<br>
            ${m.explanation}
        </div>`;
    }
    document.getElementById("result").innerHTML = html;
}

loadTest();