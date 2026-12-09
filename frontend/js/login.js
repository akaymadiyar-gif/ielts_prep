async function login() {
    const response = await fetch("/login", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
            login: document.getElementById("login-login").value,
            password: document.getElementById("login-password").value,
        }),
    });
    await finish(response);
}

async function register() {
    const response = await fetch("/register", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
            name: document.getElementById("reg-name").value,
            login: document.getElementById("reg-login").value,
            password: document.getElementById("reg-password").value,
        }),
    });
    await finish(response);
}

async function finish(response) {
    const data = await response.json();

    if (!response.ok) {
        if (typeof data.detail === "string") {
            document.getElementById("error").textContent = data.detail;
        } else {
            document.getElementById("error").textContent = "Проверь данные: логин от 3 символов, пароль от 6";
        }
        return;
    }

    localStorage.setItem("student_id", data.student_id);
    localStorage.setItem("name", data.name);
    window.location.href = "/home.html";
}