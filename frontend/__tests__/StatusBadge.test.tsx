import { render, screen } from "@testing-library/react";
import { describe, expect, it } from "vitest";
import StatusBadge from "@/components/StatusBadge";

describe("StatusBadge", () => {
  it("空室ステータスを表示する", () => {
    render(<StatusBadge status="vacant" />);
    expect(screen.getByText("空室")).toBeInTheDocument();
  });

  it("清掃中ステータスを表示する", () => {
    render(<StatusBadge status="cleaning" />);
    expect(screen.getByText("清掃中")).toBeInTheDocument();
  });
});
