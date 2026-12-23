const noOfFiles = document.getElementById("number"); //number of files
const fileList = document.getElementById("file-list");//Names of files

const fileInput = document.getElementById("file-input");//file input form
const uploadBtn = document.getElementById("upload-btn");//file input form
const statusText = document.getElementById("status-file-upload");//file input form

async function countFiles() {
    const response = await fetch("/count?path=/storage&reccur=1");
    const data = await response.text();
    noOfFiles.textContent = "No of files stored : " + data;
}

async function displayNames() {
    const response = await fetch("/names?path=/storage");
    const data = await response.json();

    fileList.innerHTML = "";
    Object.values(data).forEach(name => {
        const li = document.createElement("h2");
        const btn = document.createElement("button");
        li.textContent = name;
        btn.textContent = "Download";
        btn.addEventListener("click", () => {
            const rest = name.replace(/^[\\/]*storage[\\/]/, "");
            // "//storage/docs/2.txt" → "docs/2.txt"
            window.open("/read?path=" + encodeURIComponent(rest), "_blank");

        });
        fileList.appendChild(li);
        fileList.appendChild(btn);
    });
}

async function uploadFile() {
    const file = fileInput.files[0];
    if (!file) {
        statusText.textContent = "Choose a file first";
        return 1;
    }

    const formData = new FormData();
    formData.append("file", file);

    uploadBtn.disabled = true;
    statusText.textContent = "Uploading.....";

    try {
        const response = await fetch("/upload", {
            method: "POST",
            body: formData,
        });
        const result = await response.json();

        if (!response.ok) {
            statusText.textContent = "Error: " + result.detail;
            return;
        }

        statusText.textContent = "Uploaded: " + result.filename;
        fileInput.value = "";
        displayNames(); // refresh the list
        countFiles();
    } catch (err) {
        statusText.textContent = "Upload failed.";
    } finally {
        uploadBtn.disabled = false;
    }

}

uploadBtn.addEventListener("click", uploadFile);
displayNames();
countFiles();