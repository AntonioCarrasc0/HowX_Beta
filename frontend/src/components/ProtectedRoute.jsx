/* WRAPPER DE RUTAS --> es el “portero” que controla el acceso a la rutas.
    // 1. Comprueba si el usuario tiene un access token válido mediante la función auth
    // 2. Si está caducado, intenta renovar el token usando el refresh token.
    // 3. Según el resultado:
        // 3.1. Si todo va bien → deja pasar y renderiza children.
        // 3.2. Si no hay token / no se puede renovar → redirige a /login.
        // 3.3. Mientras decide → muestra Loading.... */

import {Navigate} from "react-router-dom"; // Componente de React Router para redirigir a otra ruta.
import {jwtDecode} from "jwt-decode"; // Función que decodifica el JWT para leer sus campos (como exp).
import api from "../api"; // Nuestra instancia de axios ya configurada (con baseURL e interceptor de auth).
import { REFRESH_TOKEN, ACCESS_TOKEN } from "../constants"; // Nombres de las claves en localStorage.
import { useState, useEffect } from "react"; // Hooks de React.

/* Nota: Los hooks son funciones especiales que te permiten usar características avanzadas de React 
 ... (estado, ciclo de vida, contexto, memoización, etc.) dentro de componentes funcionales. */

function ProtectedRoute({children}){
    const [isAuthorized, setIsAuthorized] = useState(null); // Inicializamos nuestras variables de estado a null. 
    // Las ponemos a n ull y no a true o false porque inicialmente no sabemos todavía si SÍ o si NO tenemos los tokens.

    useEffect(() => { // Este bloque se ejecuta una sola vez, al montar el componente (dependencias vacías []).
        // Llamamos a la función auth() (que es async).
        auth().catch(() => setIsAuthorized(false)) // Si auth() lanza un error no controlado, se hace setIsAuthorized(false).
    }, [])

    // Función que actualice automáticamente el Token de acceso
    const refreshToken = async () => {
        const refreshToken = localStorage.getItem(REFRESH_TOKEN) // Cogemos el token de refresh que tenemos almacenado localmente.
        try {
            const res = await api.post("/api/token/refresh/", { // creamos una request de tipo post en el que enviamos el token de refresh 
                refresh : refreshToken,
            });
            if (res.status == 200) { // En caso de que el request sea successfull: 
                localStorage.setItem(ACCESS_TOKEN, res.data.access) // Actualizamos el valor de ACCESS_TOKEN dentro de nuestra memoria local
                setIsAuthorized(true) // Y confirmamos que tenemos autorización. 
            } else {
                setIsAuthorized(false) // En caso de no obtener una respuesta 200 del servidor, no tenemos autorización. 
            }
        } catch (error) { // En caso de que se produzca un error intentando ejecutar el bloque anterior...
            console.log(error); // Imprimimos el error
            setIsAuthorized(false); // Denegamos la autorización.
        }
    };

    // Función que compruebe si necesitamos actualizar el token de acceso.
    const auth = async () => {
        const token = localStorage.getItem(ACCESS_TOKEN)
        if (!token){ // En caso de no encontrar el token... 
            setIsAuthorized(false) // ... no estamos autorizados
            return
        }
        // En caso de que SI haya token: 
        const decoded = jwtDecode(token) //... lo decodificamos
        const tokenExpiration = decoded.exp // Obtenemos el timestamp en segundos de cuando expira.
        const now = Date.now() / 1000 // Almacenamos el momento actual en segundos también

        if (tokenExpiration < now){ // Si ya ha expirado... 
            await refreshToken() // ... Intentamos acualizar el token.
        } else { // Si no ha expirado...
            setIsAuthorized(true) // ... La autorización es válida. 
        }
    }

    // Si todavía no se ha determinado un valor de la variable isAuthorized, mostrar "Loading..."
    /* Como comenzamos diciendo que isAuthorized = useState(null), en la práctica, 
    mostraremos loading desde el principio mientras procesamos el resto de cálculos */  
    if (isAuthorized == null){
        return <div>Loading...</div>
    }

    // Decisión final: 
    return isAuthorized? children : <Navigate to ="/login" />
    // Si isAuthorized es true → renderiza children (la página protegida).
    // Si isAuthorized es false → renderiza <Navigate to="/login" /> → redirección al login.
}

export default ProtectedRoute