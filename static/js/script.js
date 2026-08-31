const container = document.getElementById('container');
const registerTrigger = document.querySelector('.register-trigger');
const loginTrigger = document.querySelector('.login-trigger');

if (registerTrigger) {
    registerTrigger.addEventListener('click', (e) => {
        e.preventDefault();
        container.classList.add('active');
    });
}

if (loginTrigger) {
    loginTrigger.addEventListener('click', (e) => {
        e.preventDefault();
        container.classList.remove('active');
    });
}

// Forgot Password Popup
function openForgotPopup() {
    document.getElementById('forgotOverlay').classList.add('show');
}

function closeForgotPopup() {
    document.getElementById('forgotOverlay').classList.remove('show');
    const statusDiv = document.getElementById('resetStatus');
    statusDiv.style.display = 'none';
    statusDiv.textContent = '';
    document.getElementById('resetUser').value = '';
    document.getElementById('resetNewPass').value = '';
}

function handlePasswordReset() {
    const user = document.getElementById('resetUser').value.trim();
    const pass = document.getElementById('resetNewPass').value.trim();
    const statusDiv = document.getElementById('resetStatus');

    if (!user || !pass) {
        statusDiv.style.display = 'block';
        statusDiv.style.color = '#ff4d4d';
        statusDiv.textContent = '❌ Please enter both username and new password!';
        return;
    }

    fetch('/forgot-password', {
        method: 'POST',
        headers: {
            'Content-Type': 'application/json'
        },
        body: JSON.stringify({ username: user, password: pass })
    })
    .then(res => res.json().then(data => ({ ok: res.ok, data })))
    .then(({ ok, data }) => {
        statusDiv.style.display = 'block';
        if (ok && data.success) {
            statusDiv.style.color = '#00ffcc';
            statusDiv.textContent = '✅ ' + data.message;
            setTimeout(() => {
                closeForgotPopup();
            }, 1800);
        } else {
            statusDiv.style.color = '#ff4d4d';
            statusDiv.textContent = '❌ ' + (data.message || 'Error resetting password');
        }
    })
    .catch(err => {
        console.error(err);
        statusDiv.style.display = 'block';
        statusDiv.style.color = '#ff4d4d';
        statusDiv.textContent = '❌ Connection error!';
    });
}

// Admin Popup
function openAdminPopup() {
    document.getElementById('adminOverlay').classList.add('show');
}

function closeAdminPopup() {
    document.getElementById('adminOverlay').classList.remove('show');
    document.getElementById('adminError').style.display = 'none';
    document.getElementById('adminUser').value = '';
    document.getElementById('adminPass').value = '';
}

// Admin Login Check
function adminLogin() {
    const user = document.getElementById('adminUser').value;
    const pass = document.getElementById('adminPass').value;

    fetch('/admin-login', {
        method: 'POST',
        headers: {
            'Content-Type': 'application/json'
        },
        body: JSON.stringify({ username: user, password: pass })
    })
    .then(response => {
        if (response.ok) {
            window.location.href = '/admin';
        } else {
            document.getElementById('adminError').style.display = 'block';
        }
    })
    .catch(err => {
        console.error(err);
        document.getElementById('adminError').style.display = 'block';
    });
}

// Close popups when clicking outside
const adminOverlay = document.getElementById('adminOverlay');
if (adminOverlay) {
    adminOverlay.addEventListener('click', function(e) {
        if (e.target === this) closeAdminPopup();
    });
}

const forgotOverlay = document.getElementById('forgotOverlay');
if (forgotOverlay) {
    forgotOverlay.addEventListener('click', function(e) {
        if (e.target === this) closeForgotPopup();
    });
}