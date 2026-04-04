/* ============================================================
   MOCK DATA — Cursos
   Cuando el backend tenga los endpoints listos, reemplazar
   estas llamadas por api.get('/api/courses/'), etc.
   ============================================================ */

export const COURSES = [
  {
    id: 1,
    title: "Diseño UX/UI desde cero",
    subtitle: "Aprende a diseñar interfaces modernas con Figma y principios de usabilidad.",
    instructor: "Laura Gómez",
    modality: "online",
    totalModules: 5,
    totalLessons: 24,
    totalMinutes: 310,
    progress: 35,          // % completado
    color: "#4A6CF7",      // color del thumbnail placeholder
    colorLight: "#EEF1FD",
    certificate: true,
    sections: [
      {
        id: 101,
        title: "Introducción al diseño",
        order: 1,
        lessons: [
          { id: 1001, title: "¿Qué es UX y por qué importa?", type: "video", duration: 8, completed: true,  bunnyLibraryId: "123456", bunnyVideoId: "aabbcc11-2233-4455-6677-8899aabbccdd" },
          { id: 1002, title: "Herramientas del diseñador",     type: "video", duration: 12, completed: true,  bunnyLibraryId: "123456", bunnyVideoId: "bbccdd22-3344-5566-7788-99aabbccddee" },
          { id: 1003, title: "Quiz: fundamentos",              type: "quiz",  duration: 5,  completed: false, bunnyLibraryId: null,     bunnyVideoId: null },
        ],
      },
      {
        id: 102,
        title: "Investigación de usuarios",
        order: 2,
        lessons: [
          { id: 1004, title: "Entrevistas y encuestas",        type: "video", duration: 15, completed: true,  bunnyLibraryId: "123456", bunnyVideoId: "ccddee33-4455-6677-8899-aabbccddeeff" },
          { id: 1005, title: "Personas y mapas de empatía",    type: "video", duration: 18, completed: false, bunnyLibraryId: "123456", bunnyVideoId: "ddeeff44-5566-7788-99aa-bbccddeeff00" },
          { id: 1006, title: "Análisis de competencia",        type: "reading", duration: 10, completed: false, bunnyLibraryId: null,   bunnyVideoId: null },
        ],
      },
      {
        id: 103,
        title: "Wireframes y prototipos",
        order: 3,
        lessons: [
          { id: 1007, title: "Sketching rápido",               type: "video", duration: 14, completed: false, bunnyLibraryId: "123456", bunnyVideoId: "eeff0055-6677-8899-aabb-ccddeeff0011" },
          { id: 1008, title: "Wireframes en Figma",            type: "video", duration: 22, completed: false, bunnyLibraryId: "123456", bunnyVideoId: "ff001166-7788-99aa-bbcc-ddeeff001122" },
          { id: 1009, title: "Prototipo interactivo",          type: "video", duration: 28, completed: false, bunnyLibraryId: "123456", bunnyVideoId: "00112277-8899-aabb-ccdd-eeff00112233" },
        ],
      },
      {
        id: 104,
        title: "Diseño visual",
        order: 4,
        lessons: [
          { id: 1010, title: "Tipografía y color",             type: "video", duration: 16, completed: false, bunnyLibraryId: "123456", bunnyVideoId: "11223388-99aa-bbcc-ddee-ff0011223344" },
          { id: 1011, title: "Componentes y Design Systems",   type: "video", duration: 25, completed: false, bunnyLibraryId: "123456", bunnyVideoId: "22334499-aabb-ccdd-eeff-001122334455" },
        ],
      },
      {
        id: 105,
        title: "Presentación y entrega",
        order: 5,
        lessons: [
          { id: 1012, title: "Cómo presentar tu diseño",       type: "video", duration: 11, completed: false, bunnyLibraryId: "123456", bunnyVideoId: "334455aa-bbcc-ddee-ff00-112233445566" },
          { id: 1013, title: "Handoff al equipo de desarrollo", type: "reading", duration: 8, completed: false, bunnyLibraryId: null,  bunnyVideoId: null },
          { id: 1014, title: "Quiz final",                      type: "quiz",  duration: 10, completed: false, bunnyLibraryId: null,   bunnyVideoId: null },
        ],
      },
    ],
  },
  {
    id: 2,
    title: "Python para Data Science",
    subtitle: "De cero a análisis de datos real con Pandas, NumPy y visualización.",
    instructor: "Carlos Ruiz",
    modality: "online",
    totalModules: 4,
    totalLessons: 18,
    totalMinutes: 240,
    progress: 0,
    color: "#f59e0b",
    colorLight: "#FEF3C7",
    certificate: true,
    sections: [
      {
        id: 201,
        title: "Fundamentos de Python",
        order: 1,
        lessons: [
          { id: 2001, title: "Variables y tipos de datos",     type: "video", duration: 10, completed: false, bunnyLibraryId: "123456", bunnyVideoId: "445566bb-ccdd-eeff-0011-223344556677" },
          { id: 2002, title: "Control de flujo",               type: "video", duration: 12, completed: false, bunnyLibraryId: "123456", bunnyVideoId: "5566771c-ddee-ff00-1122-334455667788" },
          { id: 2003, title: "Funciones y módulos",            type: "video", duration: 14, completed: false, bunnyLibraryId: "123456", bunnyVideoId: "6677882d-eeff-0011-2233-445566778899" },
        ],
      },
      {
        id: 202,
        title: "NumPy y Pandas",
        order: 2,
        lessons: [
          { id: 2004, title: "Arrays con NumPy",               type: "video", duration: 18, completed: false, bunnyLibraryId: "123456", bunnyVideoId: "7788993e-ff00-1122-3344-556677889900" },
          { id: 2005, title: "DataFrames con Pandas",          type: "video", duration: 22, completed: false, bunnyLibraryId: "123456", bunnyVideoId: "8899004f-0011-2233-4455-667788990011" },
          { id: 2006, title: "Limpieza de datos",              type: "video", duration: 20, completed: false, bunnyLibraryId: "123456", bunnyVideoId: "99001150-1122-3344-5566-778899001122" },
        ],
      },
    ],
  },
  {
    id: 3,
    title: "Marketing Digital Avanzado",
    subtitle: "Estrategias SEO, SEM, redes sociales y automatización para hacer crecer tu negocio.",
    instructor: "María Torres",
    modality: "online",
    totalModules: 6,
    totalLessons: 30,
    totalMinutes: 420,
    progress: 100,
    color: "#10b981",
    colorLight: "#D1FAE5",
    certificate: true,
    sections: [],
  },
]

/* Helpers */
export function getCourseById(id) {
  return COURSES.find(c => c.id === Number(id)) || null
}

export function getLessonById(course, lessonId) {
  for (const section of course.sections) {
    const lesson = section.lessons.find(l => l.id === Number(lessonId))
    if (lesson) return { lesson, section }
  }
  return null
}

export function getAdjacentLessons(course, lessonId) {
  const allLessons = course.sections.flatMap(s => s.lessons)
  const idx = allLessons.findIndex(l => l.id === Number(lessonId))
  return {
    prev: idx > 0 ? allLessons[idx - 1] : null,
    next: idx < allLessons.length - 1 ? allLessons[idx + 1] : null,
  }
}
