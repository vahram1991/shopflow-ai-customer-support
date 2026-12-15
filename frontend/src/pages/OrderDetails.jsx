import { useEffect, useState } from "react";
import {
  ArrowLeftOutlined,
  ShoppingOutlined,
  CalendarOutlined,
  DollarOutlined,
  CheckCircleOutlined,
} from "@ant-design/icons";
import PropTypes from "prop-types";
import api from "../api/axios";
import "./OrderDetails.css";

function OrderDetails({ orderNumber, onBack }) {
  const [order, setOrder] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");
  const [refundAmount, setRefundAmount] = useState("");
  const [refundReason, setRefundReason] = useState("");
  const [eligibility, setEligibility] = useState(null);
  const [refundLoading, setRefundLoading] = useState(false);
  const [refundSubmitting, setRefundSubmitting] = useState(false);
  const [refundError, setRefundError] = useState("");
  const [refundSuccess, setRefundSuccess] = useState("");

  const handleCheckEligibility = async () => {
    setRefundError("");
    setRefundSuccess("");
    setEligibility(null);

    const amount = Number(refundAmount);

    if (!amount || amount <= 0) {
      setRefundError("Please enter a valid refund amount.");
      return;
    }

    if (refundReason.trim().length < 5) {
      setRefundError("Please provide a reason with at least 5 characters.");
      return;
    }

    setRefundLoading(true);

    try {
      const response = await api.post("/api/refunds/check-eligibility", {
        order_number: order.order_number,
        amount: amount.toFixed(2),
        reason: refundReason.trim(),
      });

      setEligibility(response.data);
    } catch (err) {
      console.error("Refund eligibility check failed:", err);

      setRefundError(
        err.response?.data?.detail ||
          "Unable to check refund eligibility. Please try again.",
      );
    } finally {
      setRefundLoading(false);
    }
  };

  const handleSubmitRefund = async () => {
    if (!eligibility?.eligible) {
      setRefundError("Please check refund eligibility first.");
      return;
    }

    setRefundError("");
    setRefundSuccess("");
    setRefundSubmitting(true);

    try {
      const response = await api.post("/api/refunds", {
        order_number: order.order_number,
        amount: Number(refundAmount).toFixed(2),
        reason: refundReason.trim(),
      });

      setRefundSuccess(
        `Refund request created successfully. Status: ${response.data.status.replaceAll("_", " ")}.`,
      );

      setEligibility(null);
      setRefundAmount("");
      setRefundReason("");
    } catch (err) {
      console.error("Refund request creation failed:", err);

      setRefundError(
        err.response?.data?.detail ||
          "Unable to submit refund request. Please try again.",
      );
    } finally {
      setRefundSubmitting(false);
    }
  };

  useEffect(() => {
    const fetchOrder = async () => {
      setLoading(true);
      setError("");

      try {
        const response = await api.get(
          `/api/orders/${encodeURIComponent(orderNumber)}`,
        );
        setOrder(response.data);
      } catch (err) {
        console.error("Order details loading failed:", err);
        setError(
          err.response?.status === 404
            ? "Order not found."
            : "Unable to load order details. Please try again.",
        );
      } finally {
        setLoading(false);
      }
    };

    fetchOrder();
  }, [orderNumber]);

  const formatDate = (date) =>
    new Date(date).toLocaleDateString("en-US", {
      year: "numeric",
      month: "long",
      day: "numeric",
    });

  if (loading) {
    return (
      <section className="order-details-page">
        <button className="back-button" onClick={onBack}>
          <ArrowLeftOutlined /> Back to My Orders
        </button>
        <p className="details-message">Loading order details...</p>
      </section>
    );
  }

  if (error) {
    return (
      <section className="order-details-page">
        <button className="back-button" onClick={onBack}>
          <ArrowLeftOutlined /> Back to My Orders
        </button>
        <p className="details-error">{error}</p>
      </section>
    );
  }

  return (
    <section className="order-details-page">
      <button className="back-button" onClick={onBack}>
        <ArrowLeftOutlined /> Back to My Orders
      </button>

      <div className="details-heading">
        <div>
          <h1>Order Details</h1>
          <p>Order #{order.order_number}</p>
        </div>

        <span className={`details-status ${order.status}`}>
          {order.status.replaceAll("_", " ")}
        </span>
      </div>

      <div className="details-info-grid">
        <div className="details-info-card">
          <CalendarOutlined />
          <div>
            <span>Order Date</span>
            <strong>{formatDate(order.created_at)}</strong>
          </div>
        </div>

        <div className="details-info-card">
          <ShoppingOutlined />
          <div>
            <span>Order Number</span>
            <strong>{order.order_number}</strong>
          </div>
        </div>
      </div>

      <div className="details-products-card">
        <h2>Order Items</h2>

        {order.items.length === 0 ? (
          <p>No product details available for this order.</p>
        ) : (
          <div className="details-items-list">
            {order.items.map((item) => (
              <div className="details-item" key={item.id}>
                <div className="details-item-icon">
                  <ShoppingOutlined />
                </div>

                <div className="details-item-info">
                  <strong>{item.product_name}</strong>
                  <span>
                    Quantity: {item.quantity} × {item.unit_price}{" "}
                    {order.currency}
                  </span>
                </div>

                <strong className="details-item-total">
                  {Number(item.line_total).toFixed(2)} {order.currency}
                </strong>
              </div>
            ))}
          </div>
        )}

        <div className="details-total">
          <div>
            <DollarOutlined />
            <span>Total</span>
          </div>
          <strong>
            {Number(order.total_amount).toFixed(2)} {order.currency}
          </strong>
        </div>
      </div>

      {order.status === "delivered" && (
        <div className="refund-form-card">
          <h2>Request a Refund</h2>
          <p>
            Submit a refund request for this order. All requests require
            approval from our support team.
          </p>

          <div className="refund-form">
            <label htmlFor="refund-amount">
              Refund Amount ({order.currency})
            </label>
            <input
              id="refund-amount"
              type="number"
              min="0.01"
              max={order.total_amount}
              step="0.01"
              value={refundAmount}
              onChange={(event) => {
                setRefundAmount(event.target.value);
                setEligibility(null);
                setRefundError("");
                setRefundSuccess("");
              }}
              placeholder="Enter refund amount"
            />

            <label htmlFor="refund-reason">Reason for Refund</label>
            <textarea
              id="refund-reason"
              rows={4}
              value={refundReason}
              onChange={(event) => {
                setRefundReason(event.target.value);
                setEligibility(null);
                setRefundError("");
                setRefundSuccess("");
              }}
              placeholder="Explain why you are requesting a refund..."
            />

            {refundError && <div className="refund-error">{refundError}</div>}

            {eligibility && (
              <div
                className={
                  eligibility.eligible
                    ? "refund-eligibility eligible"
                    : "refund-eligibility not-eligible"
                }
              >
                {eligibility.reason}
              </div>
            )}

            {refundSuccess && (
              <div className="refund-success">{refundSuccess}</div>
            )}

            <div className="refund-actions">
              <button
                type="button"
                onClick={handleCheckEligibility}
                disabled={refundLoading || refundSubmitting}
              >
                {refundLoading ? "Checking..." : "Check Eligibility"}
              </button>

              <button
                type="button"
                onClick={handleSubmitRefund}
                disabled={
                  !eligibility?.eligible || refundLoading || refundSubmitting
                }
              >
                {refundSubmitting ? "Submitting..." : "Submit Request"}
              </button>
            </div>
          </div>
        </div>
      )}

      {order.status === "delivered" && (
        <div className="details-delivered-note">
          <CheckCircleOutlined />
          <span>This order has been delivered.</span>
        </div>
      )}
    </section>
  );
}

export default OrderDetails;

OrderDetails.propTypes = {
  orderNumber: PropTypes.string.isRequired,
  onBack: PropTypes.func.isRequired,
};
