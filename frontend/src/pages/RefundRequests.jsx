import { useEffect, useState } from "react";
import {
  ReloadOutlined,
  FileTextOutlined,
  CalendarOutlined,
  DollarOutlined,
} from "@ant-design/icons";

import api from "../api/axios";
import "./RefundRequests.css";

function RefundRequests() {
  const [refunds, setRefunds] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  const fetchRefunds = async () => {
    setLoading(true);
    setError("");

    try {
      const response = await api.get("/api/refunds/my-requests");
      setRefunds(response.data || []);
    } catch (err) {
      console.error("Refund history loading failed:", err);

      setError(
        err.response?.status === 401
          ? "Your session has expired. Please sign in again."
          : "Unable to load refund requests. Please try again.",
      );
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchRefunds();
  }, []);

  const formatDate = (date) => {
    if (!date) return "Not reviewed yet";

    return new Date(date).toLocaleString("en-US", {
      year: "numeric",
      month: "short",
      day: "numeric",
      hour: "2-digit",
      minute: "2-digit",
    });
  };

  const getStatusClass = (status) => {
    switch (status) {
      case "pending_approval":
        return "pending";
      case "approved":
        return "approved";
      case "rejected":
        return "rejected";
      default:
        return "default";
    }
  };

  const formatStatus = (status) => {
    return status.replaceAll("_", " ");
  };

  return (
    <section className="refunds-page">
      <div className="refunds-heading">
        <div>
          <h1>My Refund Requests</h1>
          <p>Track the status of your refund requests.</p>
        </div>

        <button
          className="refresh-refunds-button"
          onClick={fetchRefunds}
          disabled={loading}
        >
          <ReloadOutlined />
          Refresh
        </button>
      </div>

      {loading && (
        <div className="refunds-message">Loading your refund requests...</div>
      )}

      {!loading && error && (
        <div className="refunds-message error">
          <p>{error}</p>
          <button onClick={fetchRefunds}>Try again</button>
        </div>
      )}

      {!loading && !error && refunds.length === 0 && (
        <div className="refunds-empty">
          <FileTextOutlined />
          <h3>No refund requests yet</h3>
          <p>Your submitted refund requests will appear here.</p>
        </div>
      )}

      {!loading && !error && refunds.length > 0 && (
        <>
          <div className="refunds-summary">
            {refunds.length} {refunds.length === 1 ? "request" : "requests"}{" "}
            found
          </div>

          <div className="refunds-list">
            {refunds.map((refund) => (
              <article className="refund-card" key={refund.id}>
                <div className="refund-card-header">
                  <div className="refund-order-number">
                    <FileTextOutlined />
                    <strong>{refund.order_number}</strong>
                  </div>

                  <span
                    className={`refund-status ${getStatusClass(refund.status)}`}
                  >
                    {formatStatus(refund.status)}
                  </span>
                </div>

                <div className="refund-card-details">
                  <div className="refund-detail">
                    <DollarOutlined />
                    <div>
                      <span>Requested amount</span>
                      <strong>
                        {Number(refund.amount).toFixed(2)} {refund.currency}
                      </strong>
                    </div>
                  </div>

                  <div className="refund-detail">
                    <CalendarOutlined />
                    <div>
                      <span>Submitted</span>
                      <strong>{formatDate(refund.created_at)}</strong>
                    </div>
                  </div>
                </div>

                <div className="refund-reason">
                  <span>Reason</span>
                  <p>{refund.reason}</p>
                </div>

                {refund.review_note && (
                  <div className="refund-review-note">
                    <strong>Support team note</strong>
                    <p>{refund.review_note}</p>
                  </div>
                )}

                <div className="refund-card-footer">
                  <span>Last reviewed</span>
                  <strong>{formatDate(refund.reviewed_at)}</strong>
                </div>
              </article>
            ))}
          </div>
        </>
      )}
    </section>
  );
}

export default RefundRequests;
