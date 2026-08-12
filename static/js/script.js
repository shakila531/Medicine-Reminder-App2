/*
 * Medicine Reminder App - Frontend JavaScript
 * ---------------------------------------------
 * This script runs only on the dashboard page. Its job is to:
 *   1. Look at each medicine card's date and time.
 *   2. Compare it with the current time (kept updated every few seconds).
 *   3. Mark medicines as "Upcoming", "Due Now", or "Overdue".
 *   4. Show a banner at the top when a medicine becomes due.
 *
 * Beginner note: This is all done in the browser using plain JavaScript
 * (no extra libraries). We use `setInterval` to re-check the time
 * repeatedly, similar to a clock ticking every second.
 */

document.addEventListener("DOMContentLoaded", function () {
    const dashboardData = document.getElementById("dashboard-data");

    // If this element doesn't exist, we are not on the dashboard page,
    // so there is nothing for this script to do.
    if (!dashboardData) {
        return;
    }

    const reminderBanner = document.getElementById("reminder-banner");
    const medicineCards = document.querySelectorAll(".medicine-card");

    // Keep track of which medicines we've already announced in the banner,
    // so we don't repeat the same alert over and over.
    const announcedMedicines = new Set();

    function checkReminders() {
        // "now" is calculated fresh every time this function runs.
        const now = new Date();
        const dueSoonMedicines = [];

        medicineCards.forEach(function (card) {
            const dateStr = card.getAttribute("data-date"); // e.g. "2026-08-07"
            const timeStr = card.getAttribute("data-time"); // e.g. "14:30"
            const medicineName = card.getAttribute("data-name");

            if (!dateStr || !timeStr) {
                return;
            }

            // Combine date + time into one JavaScript Date object so we can
            // compare it directly against "now".
            const medicineDateTime = new Date(dateStr + "T" + timeStr);
            const badge = card.querySelector(".status-badge");

            // Difference in minutes between the scheduled time and now.
            // Positive = still in the future. Negative = already passed.
            const diffMinutes = (medicineDateTime - now) / (1000 * 60);

            // Reset classes before re-applying the correct one
            card.classList.remove("due-now", "overdue");

            if (diffMinutes < 0) {
                // The scheduled time has already passed -> overdue
                card.classList.add("overdue");
                if (badge) {
                    badge.textContent = "Overdue";
                    badge.className = "status-badge status-overdue";
                }
            } else if (diffMinutes <= 15) {
                // Within 15 minutes of the scheduled time -> due now
                card.classList.add("due-now");
                if (badge) {
                    badge.textContent = "Due Now";
                    badge.className = "status-badge status-due";
                }
                dueSoonMedicines.push(medicineName);
            } else {
                // More than 15 minutes away -> still upcoming
                if (badge) {
                    badge.textContent = "Upcoming";
                    badge.className = "status-badge status-pending";
                }
            }
        });

        updateBanner(dueSoonMedicines);
    }

    function updateBanner(dueSoonMedicines) {
        // Only show medicines in the banner that we haven't already shown
        const newAnnouncements = dueSoonMedicines.filter(
            (name) => !announcedMedicines.has(name)
        );

        if (newAnnouncements.length > 0) {
            newAnnouncements.forEach((name) => announcedMedicines.add(name));

            reminderBanner.style.display = "block";
            reminderBanner.textContent =
                "⏰ Reminder: It's time to take " + newAnnouncements.join(", ") + "!";

            // Also try to show a browser notification, if the user allows it.
            showBrowserNotification(newAnnouncements);
        }
    }

    function showBrowserNotification(medicineNames) {
        // The Notification API lets a web page show a system-level
        // pop-up notification, similar to a phone app notification.
        if (!("Notification" in window)) {
            return; // Browser doesn't support notifications
        }

        if (Notification.permission === "granted") {
            new Notification("Medicine Reminder", {
                body: "Time to take: " + medicineNames.join(", "),
            });
        } else if (Notification.permission !== "denied") {
            Notification.requestPermission();
        }
    }

    // Run the check immediately when the page loads...
    checkReminders();

    // ...and then keep checking every 30 seconds so the page stays live
    // without needing a manual refresh.
    setInterval(checkReminders, 30000);
});
