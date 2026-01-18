async function predictCalories() {
const data = {
gender: document.getElementById("gender").value,
age: document.getElementById("age").value,
height: document.getElementById("height").value,
weight: document.getElementById("weight").value,
duration: document.getElementById("duration").value,
heart_rate: document.getElementById("heart_rate").value,
body_temp: document.getElementById("body_temp").value
};


const res = await fetch("/predict-calories", {
method: "POST",
headers: { "Content-Type": "application/json" },
body: JSON.stringify(data)
});


const result = await res.json();
document.getElementById("result").innerText =
`🔥 Estimated Calories Burnt: ${result.calories}`;
}