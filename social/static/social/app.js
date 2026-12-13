cat << 'EOF' > social/static/social/app.js
function getCookie(name) {
    if (!document.cookie) return null;
    for (const part of document.cookie.split(";")) {
        const cookie = part.trim();
        if (cookie.startsWith(name + "=")) {
            return decodeURIComponent(cookie.slice(name.length + 1));
        }
    }
    return null;
}

document.addEventListener("DOMContentLoaded", () => {
    const csrftoken = getCookie("csrftoken");

    document.querySelectorAll(".like-btn").forEach((btn) => {
        btn.addEventListener("click", async () => {
            const postId = btn.dataset.postId;
            const res = await fetch(`/post/${postId}/like/`, {
                method: "POST",
                headers: {
                    "X-CSRFToken": csrftoken,
                    "X-Requested-With": "XMLHttpRequest",
                },
            });
            if (res.ok) {
                const data = await res.json();
                btn.classList.toggle("liked", data.liked);
                const countEl = btn.querySelector(".like-count");
                if (countEl) countEl.textContent = data.like_count;
            }
        });
    });

    document.querySelectorAll(".follow-btn").forEach((btn) => {
        btn.addEventListener("click", async () => {
            const username = btn.dataset.username;
            const res = await fetch(`/u/${username}/follow/`, {
                method: "POST",
                headers: {
                    "X-CSRFToken": csrftoken,
                    "X-Requested-With": "XMLHttpRequest",
                },
            });
            if (res.ok) {
                const data = await res.json();
                btn.classList.toggle("active", data.following);
                btn.textContent = data.following ? "Following" : "Follow";
                const followerCount = document.getElementById("follower-count");
                if (followerCount) followerCount.textContent = data.follower_count;
            }
        });
    });
});

