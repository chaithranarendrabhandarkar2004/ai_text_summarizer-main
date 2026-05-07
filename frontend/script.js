const API_URL = "http://127.0.0.1:8000";

async function summarizeText() {
    const text = document.getElementById("textInput").value;

    const formData = new FormData();
    formData.append("text", text);

    const response = await fetch(`${API_URL}/summarize-text/`, {
        method: "POST",
        body: formData
    });

    const data = await response.json();
    document.getElementById("output").innerText = data.summary;
}

async function summarizePDF() {
    const fileInput = document.getElementById("pdfFile");
    const file = fileInput.files[0];

    const formData = new FormData();
    formData.append("file", file);

    const response = await fetch(`${API_URL}/summarize-pdf/`, {
        method: "POST",
        body: formData
    });

    const data = await response.json();
    document.getElementById("output").innerText = data.summary;
}