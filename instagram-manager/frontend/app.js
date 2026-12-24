let currentUsername = '';
let currentPassword = '';
let selectedUsers = new Set();

// Login
async function login() {
    const username = document.getElementById('username').value.trim();
    const password = document.getElementById('password').value;

    if (!username || !password) {
        showMessage('login-message', 'Veuillez remplir tous les champs', 'danger');
        return;
    }

    currentUsername = username;
    currentPassword = password;

    try {
        showLoading('login-message', 'Connexion en cours...');

        const response = await axios.post('/api/auth/login', {
            username: username,
            password: password
        });

        const data = response.data;

        if (data.requires_2fa) {
            document.getElementById('login-section').style.display = 'none';
            document.getElementById('twofa-section').style.display = 'flex';
            document.getElementById('twofa-code').focus();
        } else if (data.success) {
            showMainSection();
            showMessage('login-message', data.message, 'success');
        } else {
            showMessage('login-message', data.message || 'Erreur de connexion', 'danger');
        }
    } catch (error) {
        const message = error.response?.data?.detail || error.message;
        showMessage('login-message', 'Erreur: ' + message, 'danger');
    }
}

// Login via sessionid cookie (contourne le blocage du login par mot de passe)
async function loginWithSession() {
    const username = document.getElementById('username').value.trim();
    const sessionid = document.getElementById('sessionid').value.trim();

    if (!sessionid) {
        showMessage('login-message', 'Collez la valeur du cookie sessionid', 'danger');
        return;
    }

    try {
        showLoading('login-message', 'Connexion via sessionid...');

        const response = await axios.post('/api/auth/login-session', {
            username: username,
            sessionid: sessionid
        });

        // Le service renvoie le username réel associé à la session
        currentUsername = response.data.username || username;
        currentPassword = '';
        showMainSection();
        showMessage('login-message', response.data.message, 'success');
    } catch (error) {
        const message = error.response?.data?.detail || error.message;
        showMessage('login-message', message, 'danger');
    }
}

// Verify 2FA
async function verify2FA() {
    const code = document.getElementById('twofa-code').value.trim();

    if (!code || code.length !== 6) {
        alert('Code 2FA invalide (6 chiffres requis)');
        return;
    }

    try {
        const response = await axios.post('/api/auth/verify-2fa', {
            username: currentUsername,
            password: currentPassword,
            code: code
        });

        const data = response.data;

        if (data.success) {
            showMainSection();
        } else {
            alert(data.message || 'Vérification 2FA échouée');
        }
    } catch (error) {
        const message = error.response?.data?.detail || error.message;
        alert('Erreur: ' + message);
    }
}

// Show main section
function showMainSection() {
    document.getElementById('login-section').style.display = 'none';
    document.getElementById('twofa-section').style.display = 'none';
    document.getElementById('main-section').style.display = 'block';
}

// Analyze followers
async function analyzeFollowers() {
    const btn = document.getElementById('analyze-btn');
    const originalText = btn.innerHTML;

    try {
        btn.disabled = true;
        btn.innerHTML = '<span class="spinner-border spinner-border-sm me-2"></span>Analyse en cours...';

        const response = await axios.get(`/api/followers/analyze/${currentUsername}`);
        const data = response.data;

        // Display stats
        document.getElementById('stats').innerHTML = `
            <div class="stat-item">
                <span class="stat-label"><i class="fas fa-users"></i> Abonnés</span>
                <span class="stat-value">${data.followers_count.toLocaleString()}</span>
            </div>
            <div class="stat-item">
                <span class="stat-label"><i class="fas fa-user-plus"></i> Abonnements</span>
                <span class="stat-value">${data.following_count.toLocaleString()}</span>
            </div>
            <div class="stat-item">
                <span class="stat-label"><i class="fas fa-user-times"></i> Non-abonnés</span>
                <span class="stat-value text-danger">${data.non_followers_count.toLocaleString()}</span>
            </div>
        `;

        // Display results
        const resultsDiv = document.getElementById('results');
        resultsDiv.innerHTML = '';

        if (data.non_followers.length === 0) {
            resultsDiv.innerHTML = '<div class="alert alert-info">🎉 Tous vos abonnements vous suivent en retour!</div>';
        } else {
            data.non_followers.forEach(user => {
                const div = document.createElement('div');
                div.className = 'user-item' + (user.is_protected ? ' protected' : '');
                div.innerHTML = `
                    <span>
                        <i class="fas ${user.is_protected ? 'fa-shield-alt' : 'fa-user'}"></i>
                        <strong>@${user.username}</strong>
                        ${user.full_name ? `<br><small class="text-muted">${user.full_name}</small>` : ''}
                    </span>
                    ${user.is_protected ? '<span class="badge bg-success">Protégé</span>' : ''}
                `;
                div.dataset.pk = user.pk;
                div.dataset.username = user.username;
                div.dataset.protected = user.is_protected;

                if (!user.is_protected) {
                    div.onclick = () => toggleUserSelection(div, user.pk);
                }

                resultsDiv.appendChild(div);
            });
        }

        document.getElementById('actions').style.display = data.non_followers.length > 0 ? 'block' : 'none';
        selectedUsers.clear();
        updateSelectedCount();

    } catch (error) {
        const message = error.response?.data?.detail || error.message;
        alert('Erreur lors de l\'analyse: ' + message);
    } finally {
        btn.disabled = false;
        btn.innerHTML = originalText;
    }
}

// Toggle user selection
function toggleUserSelection(element, pk) {
    if (element.dataset.protected === 'true') return;

    if (selectedUsers.has(pk)) {
        selectedUsers.delete(pk);
        element.classList.remove('selected');
    } else {
        selectedUsers.add(pk);
        element.classList.add('selected');
    }
    updateSelectedCount();
}

// Update selected count
function updateSelectedCount() {
    const elem = document.getElementById('selected-count');
    if (elem) {
        elem.textContent = selectedUsers.size;
    }
}

// Clear selection
function clearSelection() {
    selectedUsers.clear();
    document.querySelectorAll('.user-item.selected').forEach(el => {
        el.classList.remove('selected');
    });
    updateSelectedCount();
}

// Unfollow selected
async function unfollowSelected() {
    if (selectedUsers.size === 0) {
        alert('Veuillez sélectionner des utilisateurs');
        return;
    }

    if (!confirm(`Êtes-vous sûr de vouloir désabonner ${selectedUsers.size} utilisateur(s) ?\n\n⚠️ Cette action est irréversible!`)) {
        return;
    }

    try {
        const response = await axios.post(`/api/followers/unfollow/${currentUsername}`, {
            user_pks: Array.from(selectedUsers)
        });

        alert(`✅ ${response.data.message}\n\nLa tâche de désabonnement a démarré en arrière-plan.\nVous pouvez rafraîchir l'analyse dans quelques secondes.`);

        clearSelection();

        // Refresh after 5 seconds
        setTimeout(() => {
            if (confirm('Voulez-vous rafraîchir l\'analyse maintenant ?')) {
                analyzeFollowers();
            }
        }, 5000);

    } catch (error) {
        const message = error.response?.data?.detail || error.message;
        alert('Erreur: ' + message);
    }
}

// Add to protected
async function addToProtected() {
    if (selectedUsers.size === 0) {
        alert('Veuillez sélectionner des utilisateurs');
        return;
    }

    try {
        const userElements = Array.from(document.querySelectorAll('.user-item.selected'));

        for (const elem of userElements) {
            const username = elem.dataset.username;
            await axios.post('/api/followers/exceptions/add', {
                username: username
            });
        }

        alert(`✅ ${selectedUsers.size} utilisateur(s) ajouté(s) à la liste de protection`);
        clearSelection();
        analyzeFollowers();

    } catch (error) {
        const message = error.response?.data?.detail || error.message;
        alert('Erreur: ' + message);
    }
}

// View protected accounts
async function viewProtected() {
    try {
        const response = await axios.get('/api/followers/exceptions');
        const data = response.data;

        const div = document.getElementById('protected-list');

        if (data.length === 0) {
            div.innerHTML = '<div class="alert alert-info mt-3">Aucun compte protégé</div>';
        } else {
            let html = '<div class="mt-3"><strong>Total: ' + data.length + ' compte(s)</strong><ul class="list-group mt-2">';
            data.forEach(username => {
                html += `<li class="list-group-item d-flex justify-content-between align-items-center">
                    <span><i class="fas fa-shield-alt text-success"></i> @${username}</span>
                    <button class="btn btn-sm btn-danger" onclick="removeProtection('${username}')">
                        <i class="fas fa-times"></i>
                    </button>
                </li>`;
            });
            html += '</ul></div>';
            div.innerHTML = html;
        }
    } catch (error) {
        alert('Erreur: ' + error.message);
    }
}

// Remove protection
async function removeProtection(username) {
    if (!confirm(`Retirer la protection de @${username} ?`)) return;

    try {
        await axios.post('/api/followers/exceptions/remove', {
            username: username
        });
        alert(`✅ @${username} retiré de la liste de protection`);
        viewProtected();
        analyzeFollowers();
    } catch (error) {
        alert('Erreur: ' + error.message);
    }
}

// Helper functions
function showMessage(elementId, message, type) {
    const elem = document.getElementById(elementId);
    if (elem) {
        elem.innerHTML = `<div class="alert alert-${type} mt-3">${message}</div>`;
    }
}

function showLoading(elementId, message) {
    const elem = document.getElementById(elementId);
    if (elem) {
        elem.innerHTML = `<div class="alert alert-info mt-3">
            <span class="spinner-border spinner-border-sm me-2"></span>${message}
        </div>`;
    }
}

// Enter key support
document.addEventListener('DOMContentLoaded', () => {
    document.getElementById('password')?.addEventListener('keypress', (e) => {
        if (e.key === 'Enter') login();
    });

    document.getElementById('twofa-code')?.addEventListener('keypress', (e) => {
        if (e.key === 'Enter') verify2FA();
    });
});

// Rendre les fonctions accessibles globalement
window.login = login;
window.loginWithSession = loginWithSession;
window.verify2FA = verify2FA;
window.showMainSection = showMainSection;
window.analyzeFollowers = analyzeFollowers;
window.toggleUserSelection = toggleUserSelection;
window.updateSelectedCount = updateSelectedCount;
window.clearSelection = clearSelection;
window.unfollowSelected = unfollowSelected;
window.addToProtected = addToProtected;
window.viewProtected = viewProtected;
window.removeProtection = removeProtection;

console.log('✅ Instagram Manager - Toutes les fonctions chargées!');
