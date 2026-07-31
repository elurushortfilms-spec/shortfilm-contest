"use strict";

const header = document.getElementById("header");
const menuButton = document.getElementById("menuButton");
const navContent = document.getElementById("navContent");
const navLinks = document.querySelectorAll(".nav-link");
const faqItems = document.querySelectorAll(".faq-item");
const revealElements = document.querySelectorAll(".reveal");


function handleHeaderScroll() {
    if (window.scrollY > 40) {
        header.classList.add("scrolled");
    } else {
        header.classList.remove("scrolled");
    }
}


function toggleMobileMenu() {
    navContent.classList.toggle("open");
    document.body.classList.toggle("menu-open");

    const icon = menuButton.querySelector("i");

    if (navContent.classList.contains("open")) {
        icon.className = "fa-solid fa-xmark";
    } else {
        icon.className = "fa-solid fa-bars";
    }
}


function closeMobileMenu() {
    navContent.classList.remove("open");
    document.body.classList.remove("menu-open");

    const icon = menuButton.querySelector("i");
    icon.className = "fa-solid fa-bars";
}


menuButton.addEventListener("click", toggleMobileMenu);

navLinks.forEach((link) => {
    link.addEventListener("click", closeMobileMenu);
});


window.addEventListener("scroll", handleHeaderScroll);
handleHeaderScroll();


faqItems.forEach((item) => {
    const question = item.querySelector(".faq-question");

    question.addEventListener("click", () => {
        const isAlreadyOpen = item.classList.contains("open");

        faqItems.forEach((faqItem) => {
            faqItem.classList.remove("open");
        });

        if (!isAlreadyOpen) {
            item.classList.add("open");
        }
    });
});


const observer = new IntersectionObserver(
    (entries) => {
        entries.forEach((entry) => {
            if (entry.isIntersecting) {
                entry.target.classList.add("visible");
                observer.unobserve(entry.target);
            }
        });
    },
    {
        threshold: 0.12
    }
);

revealElements.forEach((element) => {
    observer.observe(element);
});


const registrationDeadline = new Date(
    "2026-06-30T23:59:59+05:30"
).getTime();


function updateCountdown() {
    const now = new Date().getTime();
    const distance = registrationDeadline - now;

    const daysElement = document.getElementById("days");
    const hoursElement = document.getElementById("hours");
    const minutesElement = document.getElementById("minutes");
    const secondsElement = document.getElementById("seconds");

    if (distance <= 0) {
        daysElement.textContent = "00";
        hoursElement.textContent = "00";
        minutesElement.textContent = "00";
        secondsElement.textContent = "00";

        return;
    }

    const days = Math.floor(distance / (1000 * 60 * 60 * 24));

    const hours = Math.floor(
        (distance % (1000 * 60 * 60 * 24)) /
        (1000 * 60 * 60)
    );

    const minutes = Math.floor(
        (distance % (1000 * 60 * 60)) /
        (1000 * 60)
    );

    const seconds = Math.floor(
        (distance % (1000 * 60)) /
        1000
    );

    daysElement.textContent = String(days).padStart(2, "0");
    hoursElement.textContent = String(hours).padStart(2, "0");
    minutesElement.textContent = String(minutes).padStart(2, "0");
    secondsElement.textContent = String(seconds).padStart(2, "0");
}


updateCountdown();
setInterval(updateCountdown, 1000);


const pageSections = document.querySelectorAll("main section[id]");


function updateActiveNavigation() {
    let currentSection = "home";

    pageSections.forEach((section) => {
        const sectionTop = section.offsetTop - 150;

        if (window.scrollY >= sectionTop) {
            currentSection = section.id;
        }
    });

    navLinks.forEach((link) => {
        link.classList.remove("active");

        if (link.getAttribute("href") === `#${currentSection}`) {
            link.classList.add("active");
        }
    });
}


window.addEventListener("scroll", updateActiveNavigation);
updateActiveNavigation();