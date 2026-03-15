const form = document.getElementById("apply-form");

form.addEventListener("submit", function (e) {
  const user_id = localStorage.getItem("user_id");

  if (!user_id) {
    e.preventDefault();
    alert("請先登入");
    window.location.href = "/login";
    return;
  }

  // 不要 e.preventDefault()
  // 讓表單正常 POST 到 /checkout
});

  const data = {
    user_id: user_id,
    name: document.getElementById("name").value.trim(),
    national_id: document.getElementById("national_id").value.trim(),
    phone: document.getElementById("phone").value.trim(),
    location: document.getElementById("location").value.trim(),
    crop: document.getElementById("crop").value,
    types: document.getElementById("types").value,
    times: document.getElementById("times").value.trim(),
    account: document.getElementById("account").value.trim(),
    more_information: document.getElementById("more_information").value.trim()
  };

  const res = await fetch("http://127.0.0.1:8000/applications", {
    method: "POST",
    headers: {
      "Content-Type": "application/json"
    },
    body: JSON.stringify(data)
  });

  if (!res.ok) {
    alert("送出失敗");
    return;
  }

  form.reset();

  window.location.href = "/success_login";

});