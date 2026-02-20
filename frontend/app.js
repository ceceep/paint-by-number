document.addEventListener('DOMContentLoaded', () => {
    // Elements
    const dropZone = document.getElementById('drop-zone');
    const fileInput = document.getElementById('file-input');
    const imagePreviewContainer = document.getElementById('image-preview-container');
    const imagePreview = document.getElementById('image-preview');
    const clearImageBtn = document.getElementById('clear-image');
    const generateBtn = document.getElementById('generate-btn');
    const numColorsSelect = document.getElementById('num-colors');
    const detailLevelSelect = document.getElementById('detail-level');

    const uploadSection = document.getElementById('upload-section');
    const processingSection = document.getElementById('processing-section');
    const resultSection = document.getElementById('result-section');
    const errorSection = document.getElementById('error-section');

    const statusText = document.getElementById('status-text');
    const progressBar = document.getElementById('progress-bar');
    const resultPreview = document.getElementById('result-preview');
    const downloadBtn = document.getElementById('download-btn');
    const createAnotherBtn = document.getElementById('create-another-btn');
    const errorMessage = document.getElementById('error-message');
    const retryBtn = document.getElementById('retry-btn');

    let selectedFile = null;
    let currentJobId = null;

    // Drag and drop handlers
    dropZone.addEventListener('click', () => fileInput.click());

    dropZone.addEventListener('dragover', (e) => {
        e.preventDefault();
        dropZone.classList.add('dragover');
    });

    dropZone.addEventListener('dragleave', () => {
        dropZone.classList.remove('dragover');
    });

    dropZone.addEventListener('drop', (e) => {
        e.preventDefault();
        dropZone.classList.remove('dragover');

        const files = e.dataTransfer.files;
        if (files.length > 0 && files[0].type.startsWith('image/')) {
            handleFileSelect(files[0]);
        }
    });

    fileInput.addEventListener('change', (e) => {
        if (e.target.files.length > 0) {
            handleFileSelect(e.target.files[0]);
        }
    });

    function handleFileSelect(file) {
        selectedFile = file;

        const reader = new FileReader();
        reader.onload = (e) => {
            imagePreview.src = e.target.result;
            dropZone.classList.add('hidden');
            imagePreviewContainer.classList.remove('hidden');
            generateBtn.disabled = false;
        };
        reader.readAsDataURL(file);
    }

    clearImageBtn.addEventListener('click', () => {
        selectedFile = null;
        fileInput.value = '';
        imagePreview.src = '';
        dropZone.classList.remove('hidden');
        imagePreviewContainer.classList.add('hidden');
        generateBtn.disabled = true;
    });

    // Generate button
    generateBtn.addEventListener('click', async () => {
        if (!selectedFile) return;

        showSection('processing');
        startProgressAnimation();

        const formData = new FormData();
        formData.append('file', selectedFile);
        formData.append('num_colors', numColorsSelect.value);
        formData.append('detail_level', detailLevelSelect.value);

        try {
            const response = await fetch('/api/upload', {
                method: 'POST',
                body: formData
            });

            if (!response.ok) {
                const error = await response.json();
                throw new Error(error.detail || 'Upload failed');
            }

            const data = await response.json();
            currentJobId = data.job_id;

            // Complete the progress
            progressBar.style.width = '100%';
            statusText.textContent = 'Complete!';

            setTimeout(() => {
                showResult();
            }, 500);

        } catch (error) {
            showError(error.message);
        }
    });

    function startProgressAnimation() {
        progressBar.style.width = '0%';
        statusText.textContent = 'Processing your image...';

        let progress = 0;
        const interval = setInterval(() => {
            progress += Math.random() * 15;
            if (progress > 90) {
                progress = 90;
                clearInterval(interval);
            }
            progressBar.style.width = progress + '%';

            // Update status text based on progress
            if (progress > 20 && progress < 40) {
                statusText.textContent = 'Analyzing colors...';
            } else if (progress >= 40 && progress < 60) {
                statusText.textContent = 'Creating regions...';
            } else if (progress >= 60 && progress < 80) {
                statusText.textContent = 'Drawing boundaries...';
            } else if (progress >= 80) {
                statusText.textContent = 'Generating PDF...';
            }
        }, 300);

        // Store interval to clear later if needed
        window.progressInterval = interval;
    }

    function showResult() {
        if (window.progressInterval) {
            clearInterval(window.progressInterval);
        }

        resultPreview.src = `/api/preview/${currentJobId}?t=${Date.now()}`;
        showSection('result');
    }

    function showError(message) {
        if (window.progressInterval) {
            clearInterval(window.progressInterval);
        }

        errorMessage.textContent = message;
        showSection('error');
    }

    function showSection(section) {
        uploadSection.classList.add('hidden');
        processingSection.classList.add('hidden');
        resultSection.classList.add('hidden');
        errorSection.classList.add('hidden');

        switch (section) {
            case 'upload':
                uploadSection.classList.remove('hidden');
                break;
            case 'processing':
                processingSection.classList.remove('hidden');
                break;
            case 'result':
                resultSection.classList.remove('hidden');
                break;
            case 'error':
                errorSection.classList.remove('hidden');
                break;
        }
    }

    // Download PDF
    downloadBtn.addEventListener('click', () => {
        if (currentJobId) {
            window.location.href = `/api/download/${currentJobId}`;
        }
    });

    // Reset handlers
    createAnotherBtn.addEventListener('click', reset);
    retryBtn.addEventListener('click', reset);

    function reset() {
        selectedFile = null;
        currentJobId = null;
        fileInput.value = '';
        imagePreview.src = '';
        dropZone.classList.remove('hidden');
        imagePreviewContainer.classList.add('hidden');
        generateBtn.disabled = true;
        progressBar.style.width = '0%';
        showSection('upload');
    }
});
