const data = JSON.parse(localStorage.getItem("plagiarismResult"));

const resultDiv = document.getElementById("result");

if (data) {
    resultDiv.innerHTML = `
        <p><b>Status:</b> ${data.status}</p>
        <p><b>Plagiarism Score:</b> ${data.plagiarism_score}%</p>
    `;
} else {
    resultDiv.innerHTML = "<p>No data found</p>";
}