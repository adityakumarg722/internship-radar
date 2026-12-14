const profileCsrfToken =
    document.querySelector('meta[name="csrf-token"]')?.content || "";


async function sendProfileRequest(url, payload = {}) {
    const response = await fetch(url, {
        method: "POST",
        headers: {
            "Content-Type": "application/json",
            "X-CSRF-Token": profileCsrfToken
        },
        body: JSON.stringify(payload)
    });

    const data = await response.json();

    if (!response.ok) {
        throw new Error(data.detail || "Something went wrong.");
    }

    return data;
}


// Update personal information
const profileForm = document.getElementById("profile-form");

if (profileForm) {
    profileForm.addEventListener("submit", async (event) => {
        event.preventDefault();

        const message = document.getElementById("profile-message");

        const payload = {
            full_name: document.getElementById("full-name").value.trim(),
            degree: document.getElementById("degree").value.trim(),
            graduation_year: Number(
                document.getElementById("graduation-year").value
            )
        };

        try {
            const result = await sendProfileRequest(
                "/api/profile/update",
                payload
            );

            message.textContent = result.message;
            message.style.color = "green";

        } catch (error) {
            message.textContent = error.message;
            message.style.color = "red";
        }
    });
}


// Add a new skill
const addSkillForm = document.getElementById("add-skill-form");

if (addSkillForm) {
    addSkillForm.addEventListener("submit", async (event) => {
        event.preventDefault();

        const message = document.getElementById("add-skill-message");

        const skillId = Number(
            document.getElementById("available-skill").value
        );

        const proficiency =
            document.getElementById("new-proficiency").value;

        if (!skillId) {
            message.textContent = "Please select a skill.";
            message.style.color = "red";
            return;
        }

        try {
            const result = await sendProfileRequest(
                "/api/profile/skills/add",
                {
                    skill_id: skillId,
                    proficiency: proficiency
                }
            );

            message.textContent = result.message;
            message.style.color = "green";

            window.location.reload();

        } catch (error) {
            message.textContent = error.message;
            message.style.color = "red";
        }
    });
}


// Update existing skill proficiency
document.querySelectorAll(".update-skill-button").forEach((button) => {
    button.addEventListener("click", async () => {
        const skillId = button.dataset.skillId;

        const proficiencySelect = document.getElementById(
            `proficiency-${skillId}`
        );

        const message = document.getElementById("skill-message");

        try {
            const result = await sendProfileRequest(
                `/api/profile/skills/${skillId}/update`,
                {
                    proficiency: proficiencySelect.value
                }
            );

            message.textContent = result.message;
            message.style.color = "green";

        } catch (error) {
            message.textContent = error.message;
            message.style.color = "red";
        }
    });
});


// Remove a skill
document.querySelectorAll(".remove-skill-button").forEach((button) => {
    button.addEventListener("click", async () => {
        const skillId = button.dataset.skillId;

        const confirmed = window.confirm(
            "Are you sure you want to remove this skill?"
        );

        if (!confirmed) {
            return;
        }

        const message = document.getElementById("skill-message");

        try {
            const result = await sendProfileRequest(
                `/api/profile/skills/${skillId}/remove`
            );

            message.textContent = result.message;
            message.style.color = "green";

            window.location.reload();

        } catch (error) {
            message.textContent = error.message;
            message.style.color = "red";
        }
    });
});