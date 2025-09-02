document.addEventListener('DOMContentLoaded', () => {
    const btn = document.getElementById('theme-toggle');
    const topbar = document.querySelector('#topbar');

    function applyTheme(theme) {
        document.body.classList.remove('dark');
        topbar.classList.remove('dark');

        if (theme === 'dark') {
            document.body.classList.add('dark');
            topbar.classList.add('dark');
            btn.innerText = '🌙 Light';
        } else {
            btn.innerText = '☀️ Dark';
        }
        localStorage.setItem('theme', theme);
    }

    applyTheme('light');

    btn.addEventListener('click', () => {
        const newTheme = document.body.classList.contains('dark') ? 'light' : 'dark';
        applyTheme(newTheme);
    });

    document.body.style.transition = 'background-color 0.3s, color 0.3s';
    topbar.style.transition = 'background-color 0.3s, color 0.3s';
});

function getCookie(name) {
    let cookieValue = null;
    if (document.cookie && document.cookie !== '') {
        const cookies = document.cookie.split(';');
        for (let cookie of cookies) {
            cookie = cookie.trim();
            if (cookie.startsWith(name + '=')) {
                cookieValue = decodeURIComponent(cookie.substring(name.length + 1));
                break;
            }
        }
    }
    return cookieValue;
}
const csrftoken = getCookie('csrftoken');

// ---------- Edit post ----------
document.querySelectorAll('.edit-btn').forEach(editBtn => {
    editBtn.addEventListener('click', event => {
        const card = event.target.closest('.card');
        const postId = card.dataset.postId;
        const contentP = card.querySelector('.post-content');
        const oldText = contentP.innerText;

        const textarea = document.createElement('textarea');
        textarea.className = 'form-control mb-2 rounded-2 shadow-sm';
        textarea.value = oldText;
        contentP.replaceWith(textarea);

        const save = document.createElement('button');
        save.className = 'btn btn-sm btn-success me-2 rounded-pill shadow-sm';
        save.innerText = 'Save';
        const cancel = document.createElement('button');
        cancel.className = 'btn btn-sm btn-secondary rounded-pill shadow-sm';
        cancel.innerText = 'Cancel';

        const container = event.target.parentElement;
        container.prepend(save);
        container.prepend(cancel);
        event.target.style.display = 'none';

        cancel.addEventListener('click', () => location.reload());
        save.addEventListener('click', () => {
            fetch(`/edit/${postId}/`, {
                method: 'PUT',
                headers: {
                    'X-CSRFToken': csrftoken,
                    'Content-Type': 'application/json'
                },
                body: JSON.stringify({ content: textarea.value })
            })
            .then(r => r.json())
            .then(data => {
                if (data.error) { alert(data.error); return; }
                location.reload();
            })
            .catch(() => alert('Network error'));
        });
    });
});

document.querySelectorAll('.like-btn').forEach(likeBtn => {
  likeBtn.style.transition = 'background-color 0.2s, transform 0.2s';
  likeBtn.addEventListener('mouseover', () => likeBtn.style.transform = 'scale(1.1)');
  likeBtn.addEventListener('mouseout', () => likeBtn.style.transform = 'scale(1)');

  likeBtn.addEventListener('click', event => {
      const postCard = event.target.closest('.card');
      const postId = postCard.dataset.postId;
      const liked = event.target.getAttribute('data-liked') === '1';
      const action = liked ? 'unlike' : 'like';

      fetch(`/like/${postId}/`, {
          method: 'PUT',
          headers: {
              'X-CSRFToken': csrftoken,
              'Content-Type': 'application/json'
          },
          body: JSON.stringify({ action })
      })
      .then(r => r.json())
      .then(data => {
          if (data.error) return;
          const badge = event.target.querySelector('.badge');
          badge.innerText = data.likes;
          event.target.setAttribute('data-liked', liked ? '0' : '1');
      });
  });
});

