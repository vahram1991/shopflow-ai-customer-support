import { useState } from "react";
import { Button, Input, Form, Card, Typography, Alert } from "antd";
import {
  UserOutlined,
  LockOutlined,
  CustomerServiceOutlined,
} from "@ant-design/icons";
import api from "../api/axios";
import "./Login.css";
import PropTypes from "prop-types";

const { Title, Text } = Typography;

function Login({ onLogin }) {
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");

  const handleLogin = async (values) => {
    setLoading(true);
    setError("");

    try {
      const formData = new URLSearchParams();

      formData.append("username", values.email);
      formData.append("password", values.password);

      const response = await api.post("/api/auth/login", formData, {
        headers: {
          "Content-Type": "application/x-www-form-urlencoded",
        },
      });

      const token = response.data.access_token;

      localStorage.setItem("access_token", token);

      onLogin();
    } catch (err) {
      console.error("Login failed:", err);

      setError(err.response?.data?.detail || "Login failed. Please try again.");
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="login-page">
      <Card className="login-card" bordered={false}>
        <div className="login-brand">
          <div className="brand-icon">
            <CustomerServiceOutlined />
          </div>

          <Title level={3}>ShopFlow</Title>
          <Text type="secondary">AI Customer Support</Text>
        </div>

        <Title level={4}>Welcome back</Title>
        <Text type="secondary">Sign in to continue to your account.</Text>

        {error && (
          <Alert
            message={error}
            type="error"
            showIcon
            style={{ marginTop: 20 }}
          />
        )}

        <Form
          layout="vertical"
          onFinish={handleLogin}
          style={{ marginTop: 25 }}
        >
          <Form.Item
            label="Email"
            name="email"
            rules={[
              { required: true, message: "Please enter your email" },
              { type: "email", message: "Enter a valid email" },
            ]}
          >
            <Input
              size="large"
              prefix={<UserOutlined />}
              placeholder="customer@example.com"
            />
          </Form.Item>

          <Form.Item
            label="Password"
            name="password"
            rules={[{ required: true, message: "Please enter your password" }]}
          >
            <Input.Password
              size="large"
              prefix={<LockOutlined />}
              placeholder="Enter your password"
            />
          </Form.Item>

          <Button
            type="primary"
            htmlType="submit"
            size="large"
            block
            loading={loading}
          >
            Sign in
          </Button>
        </Form>
      </Card>
    </div>
  );
}

export default Login;

Login.propTypes = {
  onLogin: PropTypes.func.isRequired,
};
