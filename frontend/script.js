const imageInput = document.getElementById("imageInput");
const preview = document.getElementById("preview");
const previewContainer = document.getElementById("previewContainer");
const analyzeBtn = document.getElementById("analyzeBtn");
const loading = document.getElementById("loading");
const result = document.getElementById("result");

const aiProbability = document.getElementById("aiProbability");
const realProbability = document.getElementById("realProbability");

const aiBar = document.getElementById("aiBar");
const realBar = document.getElementById("realBar");

let selectedFile = null;


// ======================================
// IMAGE SELECT
// ======================================

imageInput.addEventListener("change", function () {

    selectedFile = this.files[0];

    if (!selectedFile) {
        analyzeBtn.disabled = true;
        return;
    }

    const imageURL = URL.createObjectURL(selectedFile);

    preview.src = imageURL;

    previewContainer.classList.remove("hidden");

    analyzeBtn.disabled = false;

    result.classList.add("hidden");
});


// ======================================
// ANALYZE IMAGE
// ======================================

analyzeBtn.addEventListener("click", async function () {

    if (!selectedFile) {
        return;
    }

    loading.classList.remove("hidden");

    analyzeBtn.disabled = true;

    result.classList.add("hidden");


    const formData = new FormData();

    formData.append("file", selectedFile);


    try {

        // ==================================
        // CALL BACKEND
        // ==================================

        const response = await fetch(
            "http://127.0.0.1:8000/predict",
            {
                method: "POST",
                body: formData
            }
        );


        const data = await response.json();


        if (!response.ok) {

            throw new Error(
                data.detail || "Prediction failed."
            );

        }


        console.log("Backend Response:", data);


        // ==================================
        // AI OR NOT RESPONSE
        // ==================================

        const report =
            data?.result?.report;


        if (!report) {

            throw new Error(
                "Invalid AI or Not response."
            );

        }


        // ==================================
        // AI DATA
        // ==================================

        const aiGenerated =
            report.ai_generated;


        const aiData =
            aiGenerated?.ai;


        const humanData =
            aiGenerated?.human;


        // ==================================
        // CONFIDENCE
        // ==================================

        const aiConfidence =
            Number(aiData?.confidence || 0) * 100;


        const humanConfidence =
            Number(humanData?.confidence || 0) * 100;


        // ==================================
        // VERDICT
        // ==================================

        const verdict =
            aiGenerated?.verdict;


        // ==================================
        // SHOW AI PROBABILITY
        // ==================================

        aiProbability.textContent =
            aiConfidence.toFixed(2) + "%";


        realProbability.textContent =
            humanConfidence.toFixed(2) + "%";


        aiBar.style.width =
            aiConfidence + "%";


        realBar.style.width =
            humanConfidence + "%";


        // ==================================
        // RESULT TITLE
        // ==================================

        // Your current HTML has only
        // resultTitle, so use that.

        const resultTitle =
            document.getElementById("resultTitle");


        if (resultTitle) {

            if (verdict === "ai") {

                resultTitle.textContent =
                    "⚠ Likely AI Generated";

            } else {

                resultTitle.textContent =
                    "✓ Likely Real";

            }

        }


        // ==================================
        // SHOW RESULT
        // ==================================

        result.classList.remove("hidden");


        console.log(
            "AI Probability:",
            aiConfidence.toFixed(2) + "%"
        );

        console.log(
            "Real Probability:",
            humanConfidence.toFixed(2) + "%"
        );


    }
    catch (error) {

        console.error(
            "Prediction Error:",
            error
        );

        alert(
            "Error: " + error.message
        );

    }
    finally {

        loading.classList.add("hidden");

        analyzeBtn.disabled = false;

    }

});