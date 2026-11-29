// Обновление времени каждую секунду (запрашиваем с бэкенда)
async function fetchTime() {
    try {
        const response = await fetch('/api/time');
        const data = await response.json();
        if (data.formatted) {
            // data.formatted = "DD.MM.YYYY HH:MM:SS"
            const [datePart, timePart] = data.formatted.split(' ');
            document.querySelector('.time-value').innerText = timePart || '--:--:--';
            document.querySelector('.date-value').innerHTML = datePart || '--.--.----';
        } else {
            throw new Error('Некорректный ответ времени');
        }
    } catch (err) {
        console.error('Ошибка получения времени:', err);
        document.querySelector('.time-value').innerText = '⏳ Ошибка NTP';
    }
}

// Получение погоды
async function fetchWeather(city) {
    const weatherDiv = document.getElementById('weather-result');
    weatherDiv.innerHTML = '<div class="placeholder">⏳ Загрузка погоды...</div>';
    try {
        const response = await fetch(`/api/weather?city=${encodeURIComponent(city)}`);
        if (!response.ok) {
            const errorData = await response.json();
            throw new Error(errorData.error || 'Город не найден');
        }
        const data = await response.json();
        displayWeather(data);
    } catch (err) {
        weatherDiv.innerHTML = `<div class="placeholder">❌ Ошибка: ${err.message}</div>`;
    }
}

function displayWeather(data) {
    const current = data.current;
    const forecast = current.forecast || [];
    const city = data.city;
    const temp = current.temperature !== undefined ? `${Math.round(current.temperature)}°C` : '—';
    const wind = current.windspeed !== undefined ? `${current.windspeed} км/ч` : '—';
    const desc = current.weather_desc || '—';
    
    let forecastHtml = '<div class="forecast">';
    for (let day of forecast.slice(0, 3)) {
        forecastHtml += `
            <div class="forecast-day">
                <div class="date">${day.date}</div>
                <div>${day.min_temp}° / ${day.max_temp}°</div>
                <div>${day.condition}</div>
            </div>
        `;
    }
    forecastHtml += '</div>';

    const html = `
        <div class="current-weather">
            <div><strong>${city}</strong><br>${desc}</div>
            <div class="temp">${temp}</div>
            <div>💨 ${wind}</div>
        </div>
        <h3>Прогноз на 3 дня</h3>
        ${forecastHtml}
        <div style="font-size:0.8rem; margin-top:15px;">Обновлено: ${new Date(data.updated_at).toLocaleString()}</div>
    `;
    document.getElementById('weather-result').innerHTML = html;
}

// Инициализация и автообновление
document.addEventListener('DOMContentLoaded', () => {
    fetchTime();
    setInterval(fetchTime, 1000); // обновляем время каждую секунду
    
    const cityInput = document.getElementById('city-input');
    const getBtn = document.getElementById('get-weather-btn');
    
    getBtn.addEventListener('click', () => {
        fetchWeather(cityInput.value.trim() || 'Москва');
    });
    
    // При загрузке показываем погоду для Москвы
    fetchWeather('Москва');
});