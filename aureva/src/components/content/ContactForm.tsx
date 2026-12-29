"use client";
import { Button } from "@/components/ui/Button";
import { Field, Select, TextArea } from "@/components/ui/Field";
import { useJsonForm } from "@/hooks/useJsonForm";

export function ContactForm() {
  const { submit, pending, done, failure, errors } = useJsonForm("/api/contact");
  if (done) {
    return (
      <div role="status">
        <p className="display-md">Your message has reached us.</p>
        <p className="mt-4 max-w-md text-stone">We will reply to the email address you gave.</p>
      </div>
    );
  }
  return (
    <form
      noValidate
      className="space-y-7"
      onSubmit={(e) => {
        e.preventDefault();
        void submit(Object.fromEntries(new FormData(e.currentTarget)));
      }}
    >
      <Field name="name" label="Name" autoComplete="name" error={errors.name} />
      <Field name="email" type="email" label="Email" autoComplete="email" error={errors.email} />
      <Select name="topic" label="What is it about?" defaultValue="An order" error={errors.topic}>
        <option>An order</option>
        <option>Sizing and styling</option>
        <option>Press</option>
        <option>Something else</option>
      </Select>
      <TextArea name="message" label="Message" error={errors.message} />
      <div role="alert">{failure && !failure.fields && <p className="border-l-2 border-[#9a2f1f] pl-4">{failure.error}</p>}</div>
      <Button type="submit" disabled={pending} className="w-full sm:w-auto sm:min-w-56">
        {pending ? "Sending…" : "Send message"}
      </Button>
    </form>
  );
}
