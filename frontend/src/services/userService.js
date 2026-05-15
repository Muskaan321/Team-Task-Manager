import api from "./api";

export async function fetchUsers(params) {
  const { data } = await api.get("/users", { params });
  return data;
}
