// Aquí vamos a crear un "interceptor", que se encargará de interceptar cada request y añadir automáticamente los headers correctos. 
// Vamos a usar la biblioteca axios. En cada request, axios se encargará de comprobar si tenemos el access token. 
import axios from "axios"
import { ACCESS_TOKEN } from "./constants"

// Creamos la instancia de API
// Usamos axios.create para no referenciar una variable aún no definida.
const api = axios.create({
    baseURL: import.meta.env.VITE_API_URL // baseURL define la URL base del backend; la cual importamos desde la variable VITE_API_URL definida en el archivo .env
})

// Creamos el interceptor del request.
    // Un interceptor de request es una función que se ejecuta siempre antes de que cualquier petición salga hacia el servidor.
    // Nos permite modificar la petición (añadir headers, logs, etc.) de forma centralizada, sin tener que tocar cada api.get(...) o api.post(...).
api.interceptors.request.use(
    // Función de Éxito: ejecuta antes de cada petición
    (config) => {
        const token = localStorage.getItem(ACCESS_TOKEN); //Leemos del localStorage el valor guardado bajo la clave ACCESS_TOKEN.
        if (token){ // Si hay token (no es null ni undefined ni cadena vacía)
            config.headers.Authorization = `Bearer ${token}` // Añade al objeto config (la configuración de la petición) un header. 
            // Este Es el formato estándar para tokens JWT: Bearer <token>.
        }
        return config // Es obligatorio devolver config. Si no lo devolvemos, axios no sabrá cómo seguir con la petición.
        // Resultado: Todas las peticiones hechas con api se enviarán con el header Authorization cuando haya token en localStorage.
    },
    // Función de Error: Si ocurre un error al configurar la petición (antes de enviarla), se entra aquí.
    (error) => {
        return Promise.reject(error) // Simplemente rechazamos la promesa con ese error, para que se pueda capturar luego con un .catch() o un try/catch:
    }
)

export default api // Esta línea exporta por defecto la instancia de Axios que hemos creado (api) para que podamos importarla desde cualquier otro archivo del frontend React.
