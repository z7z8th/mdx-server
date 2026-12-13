// inhections.js

document.addEventListener("DOMContentLoaded", function () {
    document.body.addEventListener("click", function (event) {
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

// function getActualContentHeight() {
//   const body = document.body;
//   const bodyStyle = getComputedStyle(body);
//   const bottomPadding = parseFloat(bodyStyle.paddingBottom) || 0;
//   const bottomMargin = parseFloat(bodyStyle.marginBottom) || 0;

//   let maxBottom = body.getBoundingClientRect().bottom;

//   for (const el of body.querySelectorAll("*")) {
//     const rect = el.getBoundingClientRect();
//     if (rect.height > 0 && rect.bottom > maxBottom) {
//       maxBottom = rect.bottom;
//     }
//   }

//   // Convert viewport-relative bottom to document height
//   const scrollTop = window.scrollY || document.documentElement.scrollTop;
//   return Math.ceil(maxBottom + scrollTop + bottomPadding + bottomMargin);
// }

// function sendHeight() {
//     // let height = Math.min(
//     //     document.documentElement.scrollHeight,
//     //     document.body ? document.body.scrollHeight : 50
//     // );
//     let height = Math.ceil(document.body.getBoundingClientRect().height);
//     // const bodyStyle = getComputedStyle(document.body);
//     // const topPadding = parseFloat(bodyStyle.paddingtop) || 0;
//     // const topMargin = parseFloat(bodyStyle.margintop) || 0;
//     // const bottomPadding = parseFloat(bodyStyle.paddingBottom) || 0;
//     // const bottomMargin = parseFloat(bodyStyle.marginBottom) || 0;
//     // height+=topPadding+topMargin+bottomPadding+bottomMargin;
//     // let height = getActualContentHeight();
//     console.log(`sendHeight ${height} of ${location.href}`);
//     window.parent.postMessage({ type: "setObjectHeight", height }, "*");
// }

// window.addEventListener("load", sendHeight);
// window.addEventListener("resize", sendHeight);
