const API = import.meta.env.VITE_API_URL || "http://127.0.0.1:8000";
export function getToken(){ return localStorage.getItem("evently_token"); }
export async function request(path, options={}) {
  const headers = {"Content-Type":"application/json", ...(options.headers||{})};
  if (getToken()) headers.Authorization = `Bearer ${getToken()}`;
  const response = await fetch(`${API}${path}`, {...options, headers});
  if (response.status === 204) return null;
  const data = await response.json().catch(()=>({detail:"Unexpected server response"}));
  if (!response.ok) {
    if (Array.isArray(data.detail)) {
      throw new Error(data.detail.map(item => item.msg || item.detail || "Invalid input").join("; "));
    }
    throw new Error(typeof data.detail === "string" ? data.detail : "Request failed");
  }
  return data;
}
