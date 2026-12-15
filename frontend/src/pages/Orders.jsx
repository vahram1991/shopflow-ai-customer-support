import { useEffect, useState } from "react";
import {
  ShoppingOutlined,
  ReloadOutlined,
  CalendarOutlined,
  DollarOutlined,
  RightOutlined,
} from "@ant-design/icons";
import PropTypes from "prop-types";
import api from "../api/axios";
import "./Orders.css";

function Orders({ onSelectOrder }) {
  const [orders, setOrders] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  const fetchOrders = async () => {
    setLoading(true);
    setError("");

    try {
      const response = await api.get("/api/orders/");
      setOrders(response.data.orders || []);
    } catch (err) {
      console.error("Orders loading failed:", err);

      if (err.response?.status === 401) {
        setError("Your session has expired. Please sign in again.");
      } else {
        setError("Unable to load your orders. Please try again.");
      }
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchOrders();
  }, []);

  const formatDate = (date) => {
    return new Date(date).toLocaleDateString("en-US", {
      year: "numeric",
      month: "short",
      day: "numeric",
    });
  };

  const getStatusClass = (status) => {
    const normalizedStatus = status.toLowerCase();

    if (normalizedStatus === "delivered") return "delivered";
    if (normalizedStatus === "shipped") return "shipped";
    if (normalizedStatus === "pending") return "pending";
    if (normalizedStatus === "cancelled") return "cancelled";

    return "default";
  };

  return (
    <section className="orders-page">
      <div className="orders-heading">
        <div>
          <h1>My Orders</h1>
          <p>View and track your recent purchases.</p>
        </div>

        <button
          className="refresh-orders-button"
          onClick={fetchOrders}
          disabled={loading}
        >
          <ReloadOutlined />
          Refresh
        </button>
      </div>

      {loading && <div className="orders-message">Loading your orders...</div>}

      {!loading && error && (
        <div className="orders-message error">
          <p>{error}</p>
          <button onClick={fetchOrders}>Try again</button>
        </div>
      )}

      {!loading && !error && orders.length === 0 && (
        <div className="orders-empty">
          <ShoppingOutlined />
          <h3>No orders yet</h3>
          <p>Your purchases will appear here.</p>
        </div>
      )}

      {!loading && !error && orders.length > 0 && (
        <>
          <div className="orders-summary">
            <span>
              {orders.length} {orders.length === 1 ? "order" : "orders"} found
            </span>
          </div>

          <div className="orders-list">
            {orders.map((order) => (
              <article
                className="order-card"
                key={order.order_id}
                role="button"
                tabIndex={0}
                onClick={() => onSelectOrder(order.order_number)}
                onKeyDown={(event) => {
                  if (event.key === "Enter" || event.key === " ") {
                    event.preventDefault();
                    onSelectOrder(order.order_number);
                  }
                }}
                aria-label={`View details for order ${order.order_number}`}
              >
                <div className="order-card-header">
                  <div className="order-number">
                    <ShoppingOutlined />
                    <strong>{order.order_number}</strong>
                  </div>

                  <span
                    className={`order-status ${getStatusClass(order.status)}`}
                  >
                    {order.status.replaceAll("_", " ")}
                  </span>
                </div>

                <div className="order-card-details">
                  <div className="order-detail">
                    <CalendarOutlined />
                    <div>
                      <span>Order date</span>
                      <strong>{formatDate(order.created_at)}</strong>
                    </div>
                  </div>

                  <div className="order-detail">
                    <DollarOutlined />
                    <div>
                      <span>Total amount</span>
                      <strong>
                        {Number(order.total_amount).toFixed(2)} {order.currency}
                      </strong>
                    </div>
                  </div>
                </div>

                <div className="order-card-footer">
                  <span>View order details</span>
                  <RightOutlined />
                </div>
              </article>
            ))}
          </div>
        </>
      )}
    </section>
  );
}

export default Orders;

Orders.propTypes = {
  onSelectOrder: PropTypes.func.isRequired,
};
