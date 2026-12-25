import { Route, Routes } from "react-router-dom";
import Layout from "../components/Layout.jsx";
import BookDetailsPage from "../pages/BookDetailsPage.jsx";
import BookSearchPage from "../pages/BookSearchPage.jsx";
import ChangePasswordPage from "../pages/ChangePasswordPage.jsx";
import CreateStaffPage from "../pages/CreateStaffPage.jsx";
import HomePage from "../pages/HomePage.jsx";
import LoginPage from "../pages/LoginPage.jsx";
import ManageBooksPage from "../pages/ManageBooksPage.jsx";
import ManageStudentsPage from "../pages/ManageStudentsPage.jsx";
import NotFoundPage from "../pages/NotFoundPage.jsx";
import RegisterPage from "../pages/RegisterPage.jsx";
import ProtectedRoute from "./ProtectedRoute.jsx";

export default function AppRoutes() {
  return (
    <Layout>
      <Routes>
        <Route path="/" element={<HomePage />} />
        <Route path="/login" element={<LoginPage />} />
        <Route path="/register" element={<RegisterPage />} />
        <Route
          path="/books"
          element={
            <ProtectedRoute>
              <BookSearchPage />
            </ProtectedRoute>
          }
        />
        <Route
          path="/books/:bookId"
          element={
            <ProtectedRoute>
              <BookDetailsPage />
            </ProtectedRoute>
          }
        />
        <Route
          path="/manage/books"
          element={
            <ProtectedRoute allowedRoles={["STAFF", "ADMIN"]}>
              <ManageBooksPage />
            </ProtectedRoute>
          }
        />
        <Route
          path="/change-password"
          element={
            <ProtectedRoute>
              <ChangePasswordPage />
            </ProtectedRoute>
          }
        />
        <Route
          path="/students"
          element={
            <ProtectedRoute allowedRoles={["STAFF", "ADMIN"]}>
              <ManageStudentsPage />
            </ProtectedRoute>
          }
        />
        <Route
          path="/staff"
          element={
            <ProtectedRoute allowedRoles={["ADMIN"]}>
              <CreateStaffPage />
            </ProtectedRoute>
          }
        />
        <Route path="*" element={<NotFoundPage />} />
      </Routes>
    </Layout>
  );
}
