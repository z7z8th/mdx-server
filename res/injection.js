// inhections.js

document.addEventListener("DOMContentLoaded", function() {
    document.body.addEventListener("click", function(event) {
        // Find the closest anchor tag relative to the clicked element
        const link = event.target.closest("a");
        if (!link) {
            return;
        }

        const tag = link.getAttribute("href");
        if (!tag) {
            return;
        }

        if (tag.startsWith("sound://")) {
            // Prevent default link navigation
            event.preventDefault();

            // Construct the audio source path
            const audioSrc = "/" + tag.substring("sound://".length);

            // Create a new HTML5 Audio object programmatically
            const audio = new Audio(audioSrc);

            // Play the audio and gracefully handle browser autoplay restrictions
            audio.play().catch(err => {
                console.error("Playback failed:", err);
            });
        }
    });
});