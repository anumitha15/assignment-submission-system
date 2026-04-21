async function submitFile() {
    const fileInput = document.getElementById("file");

    if (!fileInput || fileInput.files.length === 0) {
        alert("Please select a file");
        return;
    }

    const studentId = localStorage.getItem("student_id");  // ✅ moved here

    if (!studentId) {
        alert("Not logged in");
        window.location.href = "/";
        return;
    }

    const file = fileInput.files[0];
    const formData = new FormData();

    formData.append("file", file);
    formData.append("student_id", studentId);        // ✅ real student_id
    formData.append("assignment_id", "assignment1");

    try {
        const res = await fetch("/submit", {
            method: "POST",
            body: formData
        });

        const data = await res.json();               // ✅ declared first

        console.log("Response:", data);              // ✅ used after
        console.log("Status:", res.ok, res.status);
        console.log("Student ID:", studentId);

        if (res.ok) {
            alert("Upload successful!");
            window.location.href = `/dashboard/${studentId}`;
        } else {
            alert(data.error || "Upload failed");
        }

    } catch (err) {
        console.error(err);
        alert("Server error");
    }
}

function goBack() {
    window.location.href = "/";
}