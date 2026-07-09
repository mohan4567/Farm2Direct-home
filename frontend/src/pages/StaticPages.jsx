import React from "react";

function StaticPage({ title, children }) {
  return (
    <div className="max-w-3xl mx-auto px-6 py-16">
      <h1 className="font-display text-3xl font-bold mb-6">{title}</h1>
      <div className="prose text-gray-600 space-y-4">{children}</div>
    </div>
  );
}

export function About() {
  return (
    <StaticPage title="About Us">
      <p>
        Farm2Direct Home connects verified organic farmers directly with customers, cutting out
        middlemen so farmers earn more and customers get fresher, healthier produce.
      </p>
      <p>
        Every product on our platform carries organic certification information and farmer details,
        so you always know exactly where your food comes from.
      </p>
    </StaticPage>
  );
}

export function Contact() {
  const [sent, setSent] = React.useState(false);
  return (
    <StaticPage title="Contact Us">
      <p>Have a question? Reach out and our support team will get back to you.</p>
      {sent ? (
        <p className="text-farm-green font-medium">Thanks! Your message has been received.</p>
      ) : (
        <form className="space-y-3 not-prose" onSubmit={(e) => { e.preventDefault(); setSent(true); }}>
          <input required placeholder="Your Name" className="w-full border rounded-lg px-4 py-2" />
          <input required type="email" placeholder="Your Email" className="w-full border rounded-lg px-4 py-2" />
          <textarea required placeholder="Message" rows={4} className="w-full border rounded-lg px-4 py-2" />
          <button className="btn-primary">Send Message</button>
        </form>
      )}
      <p>Email: support@farm2directhome.example · Phone: +91 90000 00000</p>
    </StaticPage>
  );
}

export function FAQs() {
  const faqs = [
    ["Is everything on Farm2Direct Home really organic?", "Yes — every product listing shows its organic certification status and farmer details."],
    ["What are the delivery charges?", "Delivery is free above ₹499; a flat ₹49 charge applies below that threshold."],
    ["Can I pause my milk subscription?", "Yes, subscriptions can be paused, resumed, or skipped for specific delivery days from your dashboard."],
    ["What payment methods are supported?", "UPI, cards, net banking, and Cash on Delivery."],
  ];
  return (
    <StaticPage title="Frequently Asked Questions">
      {faqs.map(([q, a]) => (
        <div key={q}>
          <h3 className="font-semibold text-gray-800">{q}</h3>
          <p>{a}</p>
        </div>
      ))}
    </StaticPage>
  );
}

export function Privacy() {
  return (
    <StaticPage title="Privacy Policy">
      <p>We collect only the information needed to process your orders and improve your experience: name, contact details, delivery address, and order history.</p>
      <p>We never sell your personal data to third parties. Payment details are processed securely and are not stored on our servers.</p>
    </StaticPage>
  );
}

export function Terms() {
  return (
    <StaticPage title="Terms & Conditions">
      <p>By using Farm2Direct Home, you agree to provide accurate delivery information and to use the platform only for lawful purchases.</p>
      <p>Prices and availability are subject to change without notice based on seasonal farm supply.</p>
    </StaticPage>
  );
}

export function Refund() {
  return (
    <StaticPage title="Refund Policy">
      <p>If a product arrives damaged or spoiled, contact support within 24 hours of delivery with a photo for a full refund or replacement.</p>
      <p>Refunds for cancelled orders are processed to the original payment method within 5-7 business days.</p>
    </StaticPage>
  );
}
