import { useEffect, useState } from "react";
import {
  ReloadOutlined,
  FileTextOutlined,
  CheckCircleOutlined,
  CloseCircleOutlined,
  DollarOutlined,
  CustomerServiceOutlined,
} from "@ant-design/icons";

import api from "../api/axios";
import "./SupportDashboard.css";

function SupportDashboard() {
  const [refunds, setRefunds] = useState([]);
  const [tickets, setTickets] = useState([]);
  const [reviewNotes, setReviewNotes] = useState({});
  const [loading, setLoading] = useState(true);
  const [processingId, setProcessingId] = useState(null);
  const [error, setError] = useState("");
  const [success, setSuccess] = useState("");

  const fetchDashboard = async () => {
    setLoading(true);
    setError("");

    try {
      const [refundResponse, ticketResponse] = await Promise.all([
        api.get("/api/refunds/pending"),
        api.get("/api/support/tickets"),
      ]);

      setRefunds(refundResponse.data || []);
      setTickets(ticketResponse.data || []);
    } catch (err) {
      console.error("Support dashboard loading failed:", err);

      if (err.response?.status === 403) {
        setError("Access denied. Only support agents can view this page.");
      } else if (err.response?.status === 401) {
        setError("Your session has expired. Please sign in again.");
      } else {
        setError("Unable to load support dashboard data.");
      }
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchDashboard();
  }, []);

  const handleReview = async (refund, decision) => {
    const note = (reviewNotes[refund.id] || "").trim();

    if (note.length < 5) {
      setError("Please enter a review note with at least 5 characters.");
      setSuccess("");
      return;
    }

    setProcessingId(refund.id);
    setError("");
    setSuccess("");

    try {
      await api.post(`/api/refunds/${refund.id}/${decision}`, {
        review_note: note,
      });

      setSuccess(
        `Refund request for ${refund.order_number} was ${
          decision === "approve" ? "approved" : "rejected"
        } successfully.`,
      );

      setReviewNotes((previous) => ({
        ...previous,
        [refund.id]: "",
      }));

      await fetchDashboard();
    } catch (err) {
      console.error("Refund review failed:", err);

      setError(
        err.response?.data?.detail ||
          "Unable to review this refund request. Please try again.",
      );
    } finally {
      setProcessingId(null);
    }
  };

  const formatDate = (date) => {
    if (!date) return "Not available";

    return new Date(date).toLocaleString("en-US", {
      year: "numeric",
      month: "short",
      day: "numeric",
      hour: "2-digit",
      minute: "2-digit",
    });
  };

  const formatStatus = (status) => status.replaceAll("_", " ");

  return (
    <section className="support-dashboard">
      <div className="support-heading">
        <div>
          <h1>Support Dashboard</h1>
          <p>Manage refund requests and customer support tickets.</p>
        </div>

        <button
          className="support-refresh-button"
          onClick={fetchDashboard}
          disabled={loading || processingId !== null}
        >
          <ReloadOutlined />
          Refresh
        </button>
      </div>

      {error && <div className="support-alert error">{error}</div>}
      {success && <div className="support-alert success">{success}</div>}

      {loading ? (
        <div className="support-empty">Loading support dashboard...</div>
      ) : (
        <>
          <div className="support-overview">
            <div className="support-overview-card">
              <span>Pending Refunds</span>
              <strong>{refunds.length}</strong>
            </div>

            <div className="support-overview-card">
              <span>Total Support Tickets</span>
              <strong>{tickets.length}</strong>
            </div>
          </div>

          <div className="support-section">
            <div className="support-section-heading">
              <h2>
                <DollarOutlined />
                Pending Refund Requests
              </h2>
              <span>{refunds.length} pending</span>
            </div>

            {refunds.length === 0 ? (
              <div className="support-empty">
                <CheckCircleOutlined />
                <p>No pending refund requests.</p>
              </div>
            ) : (
              <div className="support-refunds-list">
                {refunds.map((refund) => (
                  <article className="support-refund-card" key={refund.id}>
                    <div className="support-refund-header">
                      <div>
                        <span className="support-order-label">Order</span>
                        <h3>{refund.order_number}</h3>
                      </div>

                      <span className="support-pending-status">
                        Pending approval
                      </span>
                    </div>

                    <div className="support-refund-details">
                      <div>
                        <span>Customer</span>
                        <strong>{refund.customer_email}</strong>
                      </div>

                      <div>
                        <span>Requested amount</span>
                        <strong>
                          {Number(refund.amount).toFixed(2)} {refund.currency}
                        </strong>
                      </div>

                      <div>
                        <span>Submitted</span>
                        <strong>{formatDate(refund.created_at)}</strong>
                      </div>
                    </div>

                    <div className="support-customer-reason">
                      <strong>Customer reason</strong>
                      <p>{refund.reason}</p>
                    </div>

                    <div className="support-review-form">
                      <label htmlFor={`review-${refund.id}`}>Review note</label>

                      <textarea
                        id={`review-${refund.id}`}
                        rows={3}
                        maxLength={1000}
                        value={reviewNotes[refund.id] || ""}
                        onChange={(event) => {
                          setReviewNotes((previous) => ({
                            ...previous,
                            [refund.id]: event.target.value,
                          }));
                          setError("");
                        }}
                        placeholder="Explain your approval or rejection decision..."
                        disabled={processingId === refund.id}
                      />

                      <div className="support-review-actions">
                        <button
                          className="support-approve-button"
                          onClick={() => handleReview(refund, "approve")}
                          disabled={processingId !== null}
                        >
                          <CheckCircleOutlined />
                          {processingId === refund.id
                            ? "Processing..."
                            : "Approve"}
                        </button>

                        <button
                          className="support-reject-button"
                          onClick={() => handleReview(refund, "reject")}
                          disabled={processingId !== null}
                        >
                          <CloseCircleOutlined />
                          {processingId === refund.id
                            ? "Processing..."
                            : "Reject"}
                        </button>
                      </div>
                    </div>
                  </article>
                ))}
              </div>
            )}
          </div>

          <div className="support-section">
            <div className="support-section-heading">
              <h2>
                <CustomerServiceOutlined />
                Customer Support Tickets
              </h2>
              <span>{tickets.length} total</span>
            </div>

            {tickets.length === 0 ? (
              <div className="support-empty">
                <FileTextOutlined />
                <p>No support tickets have been created yet.</p>
              </div>
            ) : (
              <div className="support-tickets-list">
                {tickets.map((ticket) => (
                  <article className="support-ticket-card" key={ticket.id}>
                    <div className="support-ticket-header">
                      <div>
                        <span className="support-order-label">
                          Support Ticket
                        </span>
                        <h3>{ticket.subject}</h3>
                      </div>

                      <div className="support-ticket-badges">
                        <span
                          className={`support-ticket-status ${ticket.status}`}
                        >
                          {formatStatus(ticket.status)}
                        </span>

                        <span
                          className={`support-ticket-priority ${ticket.priority}`}
                        >
                          {ticket.priority}
                        </span>
                      </div>
                    </div>

                    <div className="support-ticket-meta">
                      <div>
                        <span>Customer</span>
                        <strong>{ticket.customer_email}</strong>
                      </div>

                      <div>
                        <span>Created</span>
                        <strong>{formatDate(ticket.created_at)}</strong>
                      </div>

                      <div>
                        <span>Assigned to</span>
                        <strong>{ticket.assigned_to || "Unassigned"}</strong>
                      </div>
                    </div>

                    <div className="support-customer-reason">
                      <strong>Customer message</strong>
                      <p>{ticket.description}</p>
                    </div>

                    <div className="support-ticket-id">
                      Ticket ID: {ticket.id}
                    </div>
                  </article>
                ))}
              </div>
            )}
          </div>
        </>
      )}
    </section>
  );
}

export default SupportDashboard;
