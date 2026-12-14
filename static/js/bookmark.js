
const bookmarkCsrfToken = document.querySelector(
    'meta[name="csrf-token"]'
)?.content;

async function sendBookmarkRequest(internshipId, action) {
    const messageElement = document.getElementById("bookmark-message");

    if (!bookmarkCsrfToken) {
        if (messageElement) {
            messageElement.textContent =
                "Security token missing. Refresh the page.";
        }
        return false;
    }

    const response = await fetch(
        `/api/bookmarks/${internshipId}/${action}`,
        {
            method: "POST",
            headers: {
                "X-CSRF-Token": bookmarkCsrfToken
            }
        }
    );

    const result = await response.json();

    if (!response.ok) {
        throw new Error(result.detail || "Bookmark operation failed.");
    }

    return result;
}


// Internship details page
const bookmarkButton = document.getElementById("bookmark-button");

if (bookmarkButton) {
    bookmarkButton.addEventListener("click", async () => {
        const internshipId = bookmarkButton.dataset.internshipId;
        const currentAction = bookmarkButton.dataset.action;

        bookmarkButton.disabled = true;

        try {
            const result = await sendBookmarkRequest(
                internshipId,
                currentAction
            );

            const messageElement =
                document.getElementById("bookmark-message");

            if (messageElement) {
                messageElement.textContent = result.message;
            }

            if (currentAction === "add") {
                bookmarkButton.textContent = "Remove Bookmark";
                bookmarkButton.dataset.action = "remove";
            } else {
                bookmarkButton.textContent = "Bookmark Internship";
                bookmarkButton.dataset.action = "add";
            }

        } catch (error) {
            const messageElement =
                document.getElementById("bookmark-message");

            if (messageElement) {
                messageElement.textContent = error.message;
            }

        } finally {
            bookmarkButton.disabled = false;
        }
    });
}


// My Bookmarks page
const removeButtons = document.querySelectorAll(
    ".remove-bookmark-button"
);

removeButtons.forEach((button) => {
    button.addEventListener("click", async () => {
        const internshipId = button.dataset.internshipId;

        button.disabled = true;

        try {
            const result = await sendBookmarkRequest(
                internshipId,
                "remove"
            );

            const card = button.closest(".internship-card");

            if (card) {
                card.remove();
            }

            const messageElement =
                document.getElementById("bookmark-message");

            if (messageElement) {
                messageElement.textContent = result.message;
            }

            const remainingCards = document.querySelectorAll(
                ".internship-card"
            );

            if (remainingCards.length === 0) {
                const grid = document.querySelector(".internship-grid");

                if (grid) {
                    const emptyMessage = document.createElement("p");
                    emptyMessage.textContent =
                        "You haven't bookmarked any internships yet.";

                    const exploreLink = document.createElement("a");
                    exploreLink.href = "/internships";
                    exploreLink.className = "btn";
                    exploreLink.textContent = "Explore Internships";

                    grid.replaceChildren(emptyMessage, exploreLink);
                }
            }

        } catch (error) {
            const messageElement =
                document.getElementById("bookmark-message");

            if (messageElement) {
                messageElement.textContent = error.message;
            }

            button.disabled = false;
        }
    });
});
