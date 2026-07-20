const image = document.getElementById('my-image');
if (image) {
    const cropper = new Cropper(image, { aspectRatio: NaN, viewMode: 1 });

    function sendCropData(original_name) {
        const cropData = cropper.getData();

        const x = cropData.x;
        const y = cropData.y;
        const width = cropData.width;
        const height = cropData.height;

        const button = document.querySelector('.btn-primary');
        const originalText = button.textContent;
        button.textContent = 'Обработка...';
        button.disabled = true;

        fetch('/get_res', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify({
                x: x,
                y: y,
                width: width,
                height: height,
                original_name: original_name
            })
        })
        .then(response => response.json())
        .then(data => {
            if (data.status === 'success') {
                updateResultCard(data.result_url);
                showNotification('Изображение обработано!');

                button.textContent = 'Готово!';
                button.disabled = false;
                button.className = 'btn btn-success mt-2';
                button.style.width = '100%';
            } else {
                alert('Ошибка: ' + data.message);
                button.textContent = originalText;
                button.disabled = false;
            }
        })
        .catch(error => {
            console.error('Error:', error);
            alert('Произошла ошибка при обработке');
            button.textContent = originalText;
            button.disabled = false;
        });
    }
}

function showNotification(message) {
    const oldNotifications = document.querySelectorAll('.custom-notification');
    oldNotifications.forEach(el => el.remove());

    const notification = document.createElement('div');
    notification.className = 'custom-notification alert alert-success position-fixed top-0 start-50 translate-middle-x mt-3';
    notification.style.zIndex = '9999';
    notification.style.minWidth = '300px';
    notification.style.textAlign = 'center';
    notification.textContent = message;
    document.body.appendChild(notification);

    setTimeout(() => {
        if (notification.parentNode) {
            notification.remove();
        }
    }, 5000);
}

function updateResultCard(imageUrl) {
    const cardContainer = document.querySelector('.card-container');
    const cards = cardContainer.querySelectorAll('.card');
    if (cards.length >= 2) {
        const resultCard = cards[1];
        resultCard.innerHTML = `
            <img src="${imageUrl}" class="card-img-top" alt="Результат">
            <div class="card-body">
                <a href="${imageUrl}" download class="btn btn-success" style="width: 100%;">
                    Скачать результат
                </a>
                <form method="post" enctype="multipart/form-data">
                    <button type="submit" name="submit_back" class="btn btn-primary mt-2" style="width: 100%;">
                        Обработать новое изображение
                    </button>
                </form>
            </div>
        `;

        resultCard.classList.remove('empty-card');
    }
}