async function register() {
    const nameEl = document.getElementById("name");
    const emailEl = document.getElementById("email");
    const passwordEl = document.getElementById("password");
    const roleEl = document.getElementById("role");         // FIX: add role field

    if (!nameEl || !emailEl || !passwordEl || !roleEl) {
        alert("Form not found");
        return;
    }

    const name = nameEl.value.trim();
    const email = emailEl.value.trim();
    const password = passwordEl.value.trim();
    const role = roleEl.value;

    if (!name || !email || !password || !role) {            // FIX: validate role too
        alert("Please fill all fields");
        return;
    }

    try {
        const res = await fetch("/register", {              // FIX: removed hardcoded localhost
            method: "POST",
            headers: {
                "Content-Type": "application/json"
            },
            body: JSON.stringify({ name, email, password, role })  // FIX: send role
        });

        const data = await res.json();

        if (res.ok) {
            alert("Registration successful!");
            localStorage.setItem("student_id", data.student_id);
            localStorage.setItem("role", role);             // FIX: also store role
            window.location.href = "/";                     // FIX: use Flask route not .html file
        } else {
            alert(data.message || data.error || "Registration failed");
        }

    } catch (error) {
        console.error(error);
        alert("Server error");
    }
}