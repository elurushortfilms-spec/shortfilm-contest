"use strict";

const form = document.getElementById("registrationForm");
const formSteps = document.querySelectorAll(".form-step");
const progressSteps = document.querySelectorAll(".progress-step");
const progressFill = document.getElementById("progressFill");

let currentStep = 1;
const totalSteps = formSteps.length;


function showStep(stepNumber) {
    formSteps.forEach((step) => {
        step.classList.remove("active");

        if (Number(step.dataset.step) === stepNumber) {
            step.classList.add("active");
        }
    });

    progressSteps.forEach((step) => {
        const stepValue = Number(step.dataset.step);

        step.classList.remove("active", "completed");

        if (stepValue < stepNumber) {
            step.classList.add("completed");
        }

        if (stepValue === stepNumber) {
            step.classList.add("active");
        }
    });

    const progressPercentage =
        ((stepNumber - 1) / (totalSteps - 1)) * 100;

    progressFill.style.width = `${progressPercentage}%`;

    window.scrollTo({
        top: 0,
        behavior: "smooth"
    });
}


function validateCurrentStep() {
    const currentSection = document.querySelector(
        `.form-step[data-step="${currentStep}"]`
    );

    const requiredFields = currentSection.querySelectorAll("[required]");

    let isValid = true;

    requiredFields.forEach((field) => {
        const errorElement =
            field.parentElement.querySelector(".error-message");

        field.classList.remove("invalid");

        if (errorElement) {
            errorElement.textContent = "";
        }

        if (field.type === "checkbox" && !field.checked) {
            field.classList.add("invalid");
            isValid = false;
            return;
        }

        if (
            field.type !== "checkbox" &&
            field.value.trim() === ""
        ) {
            field.classList.add("invalid");

            if (errorElement) {
                errorElement.textContent = "This field is required.";
            }

            isValid = false;
        }

        if (
            field.type === "email" &&
            field.value.trim() !== "" &&
            !field.validity.valid
        ) {
            field.classList.add("invalid");

            if (errorElement) {
                errorElement.textContent =
                    "Enter a valid email address.";
            }

            isValid = false;
        }

        if (
            field.id === "phone" &&
            field.value.trim() !== "" &&
            !/^[6-9][0-9]{9}$/.test(field.value.trim())
        ) {
            field.classList.add("invalid");

            if (errorElement) {
                errorElement.textContent =
                    "Enter a valid 10-digit Indian mobile number.";
            }

            isValid = false;
        }
    });

    return isValid;
}


document.querySelectorAll(".next-button").forEach((button) => {
    button.addEventListener("click", () => {
        if (!validateCurrentStep()) {
            return;
        }

        if (currentStep < totalSteps) {
            currentStep += 1;
            showStep(currentStep);
        }
    });
});


document.querySelectorAll(".previous-button").forEach((button) => {
    button.addEventListener("click", () => {
        if (currentStep > 1) {
            currentStep -= 1;
            showStep(currentStep);
        }
    });
});


form.addEventListener("submit", (event) => {
    if (!validateCurrentStep()) {
        event.preventDefault();
    }
});


showStep(currentStep);