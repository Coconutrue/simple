const image = document.getElementById('my-image');
if (image) {
    const cropper = new Cropper(image, { aspectRatio: NaN, viewMode: 1 });

    function sendCropData(original_name) {
        const cropData = cropper.getData();

        const button = document.querySelector('.btn-primary');
        const originalText = button.textContent;
        button.textContent = 'Обработка...';
        button.disabled = true;

        fetch('/get_res', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({
                x: cropData.x,
                y: cropData.y,
                width: cropData.width,
                height: cropData.height,
                original_name: original_name
            })
        })
        .then(response => {
            if (!response.ok) {
                throw new Error('Ошибка сети: ' + response.status);
            }
            return response.json();
        })
        .then(data => {
            console.log('Получено:', data);
            if (data.status === 'success') {
                updateResultCard(data.result_url);
                showMessage('Изображение успешно обработано!', 'success');
            } else {
                showMessage(data.message || 'Ошибка обработки', 'error');
            }
            button.textContent = originalText;
            button.disabled = false;
        })
        .catch(error => {
            console.error('Ошибка:', error);
            showMessage('Произошла ошибка при обработке', 'error');
            button.textContent = originalText;
            button.disabled = false;
        });
    }
}

function updateResultCard(imageUrl) {
    const cards = document.querySelectorAll('.card');
    const resultCard = cards[1];
    if (resultCard) {
        resultCard.innerHTML = `
            <img src="${imageUrl}" class="card-img-top" alt="Результат">
            <div class="card-body">
                <a href="${imageUrl}" download class="btn btn-success" style="width: 100%;">
                    Скачать результат
                </a>
            </div>
        `;
        resultCard.classList.remove('empty-card');
    }
}

function showMessage(text, type = 'info') {
    const oldAlerts = document.querySelectorAll('.alert');
    oldAlerts.forEach(alert => alert.remove());

    const alertDiv = document.createElement('div');
    alertDiv.className = `mt-2 alert alert-${type === 'success' ? 'success' : 'danger'}`;
    alertDiv.role = 'alert';
    alertDiv.textContent = text;

    const firstCard = document.querySelector('.card');
    if (firstCard) {
        const cardBody = firstCard.querySelector('.card-body');
        cardBody.appendChild(alertDiv);
    }
}