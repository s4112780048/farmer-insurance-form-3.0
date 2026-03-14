document.addEventListener("DOMContentLoaded", function () {

  const googleBtn = document.getElementById("google-login-btn");

  if (!googleBtn) return;

  googleBtn.addEventListener("click", function () {

    console.log("Redirecting to Google Login...");

    // 導向 Flask route
    window.location.href = "/login/google";

  });

});