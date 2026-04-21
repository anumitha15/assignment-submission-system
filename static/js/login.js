async function login() {
    const email = document.getElementById("email").value;
    const password = document.getElementById("password").value;

    try {
        const response = await fetch("/login", {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({ email, password })
        });

        const data = await response.json();

        if (!response.ok) {
            alert(data.message || "Invalid credentials");
            return;
        }

        // Store real values from backend
        localStorage.setItem("student_id", data.student_id);
        localStorage.setItem("role", data.role);

        // Redirect based on role
        if (data.role === "teacher") {
            window.location.href = "/all-submissions";
        } else {
            window.location.href = `/submit-page`;
        }

    } catch (error) {
        console.error("Login error:", error);
        alert("Something went wrong. Please try again.");
    }
}