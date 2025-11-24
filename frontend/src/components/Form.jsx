/* FORMULARIO REUTILIZABLE: 
    1) Podemos usarlo para login: <Form route="/api/token/" method="login" />
    2) Podemos usarlo para register: <Form route="/api/register/" method="register" />
 */

import { useState } from "react"; // hook de React para manejar estado dentro del componente.
import api from "../api"; // api: tu instancia de axios (con baseURL, interceptores, etc.).
import { useNavigate } from "react-router-dom"; // useNavigate: hook de React Router para redirigir por código (sin <Link>).
import { ACCESS_TOKEN, REFRESH_TOKEN } from "../constants";
import "../styles/Form.css" // Importamos la hoja de estilos del formulario.
import LoadingIndicator from "./LoadingIndicator"; // Componente que muestra un spinner o texto de “cargando”.

/* FUNCIÓN FORMULARIO. 
Recibe route (endpoint al que va a hacer el POST (por ejemplo, /api/token/ o /api/register/)) 
y method (string "login" o "register" (o lo que tú definamos) para saber qué hacer con la respuesta)*/
function Form({ route, method }) {
    const [username, setUsername] = useState(""); // username: valor actual del input de usuario. setUsername: función para actualizarlo.
    const [password, setPassword] = useState(""); // password, setPassword: igual pero para la contraseña.
    const [loading, setLoading] = useState(false); // loading: indica si se está procesando la petición al servidor. setLoading: actualiza loading.
    const navigate = useNavigate(); // navigate: función para cambiar de ruta, por ejemplo navigate("/login").

    // Determinamos nombre del formulario en función del modo. El nombre se empleará en el título <h1>{name}</h1>: 
    // 1) Si method === "login" → name = "Login".
    // 2) En cualquier otro caso → "Register".
    const name = method === "login" ? "Login" : "Register";

    // Función que determina qué pasará al enviar el formulario. 
    const handleSubmit = async (e) => {
        setLoading(true); // activa el estado de “estoy cargando” para mostrar el LoadingIndicator.
        e.preventDefault(); // e.preventDefault() → evita que el formulario recargue la página (comportamiento por defecto del HTML).

        try {
            const res = await api.post(route, { username, password }) // Hacemos un POST al backend usando api.post.
            // Decidimos qué hacer con la respuesta en función de method:
            if (method === "login") { // Si method === "login"... 
                localStorage.setItem(ACCESS_TOKEN, res.data.access); // Guardamos res.data.access en localStorage bajo la clave ACCESS_TOKEN.
                localStorage.setItem(REFRESH_TOKEN, res.data.refresh); // Guardamos res.data.refresh en localStorage bajo REFRESH_TOKEN.
                navigate("/") // Navegamos a / (nuestra página principal protegida).
            } else { // Si no es login... 
                navigate("/login") // No guarda tokens y redirigimos a /login para que el usuario, una vez registrado, haga login.
            }
        } catch (error) { // si falla la petición (error de red, credenciales malas, etc.), muestra un alert(error).
            alert(error)
        } finally { // se ejecuta tanto si hay éxito como si hay error → desactiva el loading con setLoading(false).
            setLoading(false)
        }
    };

    return ( // Renderizamos el JSX que veremos por pantalla: 
        <form onSubmit={handleSubmit} className="form-container"> 
        {/* onSubmit={handleSubmit} → cuando pulsas el botón submit o Enter, se llama a esa función. ClassName="form-container" → estilos de tu CSS.*/}
            <h1>{name}</h1>
            <input
                className="form-input"
                type="text"
                value={username} 
                onChange={(e) => setUsername(e.target.value)} 
                placeholder="Username"
            />
            {/*value={username}: el valor del input viene del estado.*/}
            {/*onChange={(e) => setUsername(e.target.value)}: cada vez que escribes, actualiza username.*/}
            {/*Ahora hacemos lo mismo que arriba para el nombre, pero ahora para la contraseña*/}
            <input 
                className="form-input"
                type="password"
                value={password}
                onChange={(e) => setPassword(e.target.value)}
                placeholder="Password"
            />
            {loading && <LoadingIndicator />} {/* Añadimos un indicador de carga condicional. Renderiza <LoadingIndicator /> solo si loading es true.*/}
            <button className="form-button" type="submit"> {/* Botón de envío: type="submit" → al hacer click dispara el onSubmit del <form>.*/}
                {name}
            </button>
        </form>
    );
}

export default Form