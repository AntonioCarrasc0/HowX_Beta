// src/pages/HomePage.jsx
import React, { useState } from "react";
import "../styles/HomePage.css"

const featuredCourses = [
  {
    id: 1,
    title: "Elasticidad y Resistencia de Materiales",
    degree: "Industriales",
    description: "Domina los fundamentos que se usan en casi todas las ramas de la ingeniería.",
    tag: "🔧",
  },
  {
    id: 2,
    title: "Señales y Sistemas",
    degree: "Telecomunicaciones",
    description: "Entiende cómo se procesan y transmiten las señales en el mundo real.",
    tag: "📡",
  },
  {
    id: 3,
    title: "Gestión de Proyectos de Ingeniería",
    degree: "Organización",
    description: "Planifica, ejecuta y controla proyectos como un profesional.",
    tag: "📊",
  },
  {
    id: 4,
    title: "Mecánica de Vuelo",
    degree: "Aeronáutica",
    description: "Introduce los principios que mantienen un avión en el aire.",
    tag: "✈️",
  },
];

const testimonials = [
  {
    name: "María G.",
    degree: "Ingeniería Industrial",
    text: "Los cursos de HowX me han ayudado a entender por fin las asignaturas clave. Explicaciones claras y muy prácticas.",
  },
  {
    name: "Carlos R.",
    degree: "Telecomunicaciones",
    text: "Poder repasar a mi ritmo y tener ejercicios tipo examen ha sido un cambio total en mi forma de estudiar.",
  },
  {
    name: "Lucía P.",
    degree: "Ingeniería de Organización",
    text: "Me encanta el enfoque aplicado: casos reales, herramientas que usaré en el trabajo y un tono cercano.",
  },
];

export default function HomePage() {
  // Simulación de autenticación: cámbialo por tu lógica real (contexto, Redux, etc.)
  const [isAuthenticated] = useState(false);

  const [openDropdown, setOpenDropdown] = useState(null);
  const [mobileMenuOpen, setMobileMenuOpen] = useState(false);
  const [currentCourseIndex, setCurrentCourseIndex] = useState(0);

  const handleDropdownToggle = (name) => {
    setOpenDropdown((prev) => (prev === name ? null : name));
  };

  const nextCourse = () => {
    setCurrentCourseIndex((prev) => (prev + 1) % featuredCourses.length);
  };

  const prevCourse = () => {
    setCurrentCourseIndex((prev) =>
      prev === 0 ? featuredCourses.length - 1 : prev - 1
    );
  };

  return (
    <div className="home-root">
      {/* NAVBAR */}
      <header className="navbar">
        <div className="navbar-left">
          <span className="logo">HowX</span>
        </div>

        <button
          className="navbar-burger"
          onClick={() => setMobileMenuOpen((prev) => !prev)}
          aria-label="Toggle navigation"
        >
          <span />
          <span />
          <span />
        </button>

        <nav
          className={`navbar-right ${mobileMenuOpen ? "navbar-right-open" : ""}`}
        >
          {/* Cursos */}
          <div className="nav-item">
            <button
              className="nav-button"
              onClick={() => handleDropdownToggle("cursos")}
            >
              Cursos
              <span className="nav-arrow">
                {openDropdown === "cursos" ? "▲" : "▼"}
              </span>
            </button>
            {openDropdown === "cursos" && (
              <div className="dropdown-menu">
                <button className="dropdown-item">
                  Industriales 🔧
                </button>
                <button className="dropdown-item">
                  Telecomunicaciones 📡
                </button>
                <button className="dropdown-item">
                  Organización 🗂️
                </button>
                <button className="dropdown-item">
                  Aeronáutica ✈️
                </button>
                <button className="dropdown-item">
                  Civil 🏗️
                </button>
                <button className="dropdown-item">
                  Robótica 🤖
                </button>
                <button className="dropdown-item">
                  Química ⚗️
                </button>
              </div>
            )}
          </div>

          {/* Proyecto */}
          <div className="nav-item">
            <button
              className="nav-button"
              onClick={() => handleDropdownToggle("proyecto")}
            >
              Proyecto
              <span className="nav-arrow">
                {openDropdown === "proyecto" ? "▲" : "▼"}
              </span>
            </button>
            {openDropdown === "proyecto" && (
              <div className="dropdown-menu">
                <button className="dropdown-item">Nosotros</button>
                <button className="dropdown-item">Síguenos</button>
                <button className="dropdown-item">Colabora</button>
                <button className="dropdown-item">Contacto</button>
              </div>
            )}
          </div>

          {/* Perfil / Sign In */}
          <div className="nav-item">
            <button
              className="nav-button"
              onClick={() => handleDropdownToggle("perfil")}
            >
              {isAuthenticated ? "Perfil" : "Sign In"}
              <span className="nav-arrow">
                {openDropdown === "perfil" ? "▲" : "▼"}
              </span>
            </button>
            {openDropdown === "perfil" && (
              <div className="dropdown-menu">
                {isAuthenticated ? (
                  <>
                    <button className="dropdown-item">Mis cursos</button>
                    <button className="dropdown-item">Dashboard</button>
                    <button className="dropdown-item">Ajustes</button>
                    <button className="dropdown-item">Carrito</button>
                    <button className="dropdown-item">Ayuda!</button>
                  </>
                ) : (
                  <button className="dropdown-item">
                    Inicia sesión / Regístrate
                  </button>
                )}
              </div>
            )}
          </div>
        </nav>
      </header>

      {/* MAIN */}
      <main className="home-main">
        {/* HERO */}
        <section className="hero">
          <div className="hero-content">
            <h1 className="hero-title">
              Formación en ingeniería, optimizada con IA.
            </h1>
            <p className="hero-subtitle">
              Cursos diseñados por y para estudiantes de ingeniería. Explicaciones
              claras, ejercicios tipo examen y feedback inteligente.
            </p>
            <div className="hero-actions">
              <button className="btn-primary">Explorar cursos</button>
              <button className="btn-secondary">Ver cómo funciona</button>
            </div>
          </div>

          <div className="hero-media">
            {/* Aquí puedes incrustar una imagen o vídeo de Bunny.net */}
            <div className="hero-media-placeholder">
              <span className="hero-media-label">Vista previa</span>
              <p>
                Espacio para una imagen o vídeo demostrativo de HowX 
                (insertado desde Bunny.net).
              </p>
            </div>
          </div>
        </section>

        {/* CARRUSEL DE CURSOS DESTACADOS */}
        <section className="section">
          <div className="section-header">
            <h2>Cursos destacados</h2>
            <p>Empieza por los cursos que más impacto tienen en tu carrera.</p>
          </div>

          <div className="carousel">
            <button className="carousel-control" onClick={prevCourse}>
              ‹
            </button>

            <div className="carousel-slide">
              {featuredCourses.map((course, index) => (
                <article
                  key={course.id}
                  className={`course-card ${
                    index === currentCourseIndex ? "course-card-active" : ""
                  }`}
                >
                  <div className="course-tag">
                    {course.degree} {course.tag}
                  </div>
                  <h3 className="course-title">{course.title}</h3>
                  <p className="course-description">{course.description}</p>
                  <button className="course-button">Ver curso</button>
                </article>
              ))}
            </div>

            <button className="carousel-control" onClick={nextCourse}>
              ›
            </button>
          </div>

          <div className="carousel-dots">
            {featuredCourses.map((_, index) => (
              <button
                key={index}
                className={`carousel-dot ${
                  index === currentCourseIndex ? "carousel-dot-active" : ""
                }`}
                onClick={() => setCurrentCourseIndex(index)}
              />
            ))}
          </div>
        </section>

        {/* TESTIMONIOS */}
        <section className="section">
          <div className="section-header">
            <h2>Lo que dicen nuestros alumnos</h2>
            <p>Historias reales de estudiantes que ya usan HowX.</p>
          </div>

          <div className="testimonials-grid">
            {testimonials.map((t, idx) => (
              <article className="testimonial-card" key={idx}>
                <p className="testimonial-text">“{t.text}”</p>
                <div className="testimonial-meta">
                  <span className="testimonial-name">{t.name}</span>
                  <span className="testimonial-degree">{t.degree}</span>
                </div>
              </article>
            ))}
          </div>
        </section>
      </main>

      {/* FOOTER */}
      <footer className="footer">
        <span>© {new Date().getFullYear()} HowX. Todos los derechos reservados.</span>
        <div className="footer-links">
          <a href="/terminos">Términos y condiciones</a>
          <a href="/privacidad">Política de privacidad</a>
          <a href="/cookies">Cookies</a>
        </div>
      </footer>
    </div>
  );
}
