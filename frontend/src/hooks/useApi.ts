import { useQuery, useMutation, useQueryClient, UseQueryOptions, UseMutationOptions } from "@tanstack/react-query";
import api from "@/lib/api";
import { AxiosError, AxiosResponse } from "axios";

interface ApiError {
  error?: string;
  detail?: string;
  message?: string;
}

export function useApiQuery<TData = unknown, TError = ApiError>(
  key: string[],
  url: string,
  options?: Omit<UseQueryOptions<TData, AxiosError<TError>>, "queryKey" | "queryFn">
) {
  return useQuery<TData, AxiosError<TError>>({
    queryKey: key,
    queryFn: async () => {
      const response = await api.get<TData>(url);
      return response.data;
    },
    retry: 1,
    ...options,
  });
}

export function useApiMutation<TData = unknown, TVariables = unknown, TError = ApiError>(
  url: string,
  method: "post" | "put" | "patch" | "delete" = "post",
  options?: UseMutationOptions<AxiosResponse<TData>, AxiosError<TError>, TVariables>
) {
  const queryClient = useQueryClient();

  return useMutation<AxiosResponse<TData>, AxiosError<TError>, TVariables>({
    mutationFn: async (variables) => {
      switch (method) {
        case "post":
          return api.post<TData>(url, variables);
        case "put":
          return api.put<TData>(url, variables);
        case "patch":
          return api.patch<TData>(url, variables);
        case "delete":
          return api.delete<TData>(url);
        default:
          return api.post<TData>(url, variables);
      }
    },
    onSuccess: () => {
      queryClient.invalidateQueries();
    },
    ...options,
  });
}

export function getErrorMessage(error: unknown): string {
  if (error && typeof error === "object" && "response" in error) {
    const axiosError = error as AxiosError<ApiError>;
    return (
      axiosError.response?.data?.error ||
      axiosError.response?.data?.detail ||
      axiosError.response?.data?.message ||
      axiosError.message ||
      "An error occurred"
    );
  }
  return "An unexpected error occurred";
}

