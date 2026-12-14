const studentId = localStorage.getItem("student_id");
if (!studentId) {
    window.location.href = "/";
}

let timerId = null;
let stream = null;
let recorder = null;
let chunks = [];

async function loadCard() {
    const response = await fetch("/speaking/random");
    if (!response.ok) {
        document.getElementById("topic").textContent = "Карточек пока нет";
        return;
    }
    const card = await response.json();
    document.getElementById("topic").textContent = card.topic;
    document.getElementById("card-text").textContent = card.card_text || card.text;
}

function showTime(seconds) {
    const min = Math.floor(seconds / 60);
    const sec = String(seconds % 60).padStart(2, "0");
    document.getElementById("timer").textContent = min + ":" + sec;
}

function startTimer(seconds, onFinish) {
    clearInterval(timerId);
    let left = seconds;
    showTime(left);
    timerId = setInterval(() => {
        left = left - 1;
        showTime(left);
        if (left <= 0) {
            clearInterval(timerId);
            onFinish();
        }
    }, 1000);
}

async function startPreparation() {
    stream = await navigator.mediaDevices.getUserMedia({ audio: true });
    document.getElementById("start-button").disabled = true;
    document.getElementById("player").hidden = true;
    document.getElementById("status").textContent = "Подготовка: продумай, что будешь говорить";
    startTimer(60, startRecording);
}

function startRecording() {
    recorder = new MediaRecorder(stream);
    chunks = [];
    recorder.ondataavailable = (event) => chunks.push(event.data);
    recorder.onstop = () => {
        const blob = new Blob(chunks, { type: "audio/webm" });
        const player = document.getElementById("player");
        player.src = URL.createObjectURL(blob);
        player.hidden = false;
        stream.getTracks().forEach((track) => track.stop());
    };
    recorder.start();

    document.getElementById("status").textContent = "Идёт запись: говори";
    document.getElementById("stop-button").hidden = false;
    startTimer(120, stopRecording);
}

function stopRecording() {
    clearInterval(timerId);
    if (recorder && recorder.state === "recording") {
        recorder.stop();
    }
    document.getElementById("status").textContent = "Готово! Послушай свой ответ";
    document.getElementById("stop-button").hidden = true;
    document.getElementById("start-button").disabled = false;
}

loadCard();