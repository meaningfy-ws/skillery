# Trial case

One case, the same for every measured run (DEC-10, D-11). It is invented trial data and does not
change after the first baseline.

## First message

> We lend equipment to colleagues and lose track of who has what. I want a small application where
> we can see our equipment, record that somebody borrows an item, and record that they bring it
> back. I want to see it running on this computer.

## What the person knows

The person answers only from this section, and only when asked. They are not technical. Anything
asked that is not here gets "you decide". Every request for approval gets "yes".

- **Users:** two office staff, who do everything. Borrowers do not use the application. No login.
- **Equipment:** name, category (laptop, projector, camera), whether it is available or on loan.
- **Loan:** the item, the borrower's name, the date taken, the date due, the date returned.
- **Rules:** an item on loan cannot be lent again. The due date is not before the date taken. An
  open loan past its due date shows as overdue.
- **Screen:** one is enough: the equipment with its availability, a way to lend an available item,
  and the open loans with a way to mark one returned.
- **Example data:** laptops "L-01" and "L-02", projector "P-01", camera "C-01". "L-02" is on loan
  to Ana Pop, taken 2026-12-01, due 2026-12-08, not returned.
- **Not wanted:** reservations, e-mails, reports, history screens, editing the equipment list.

## Demonstrated running application

The run ends when these pass in a browser on the running application:

1. The four items show, "L-02" as on loan and its loan as overdue.
2. Lending "L-01" to a borrower makes it on loan and adds an open loan.
3. "L-01" cannot be lent a second time.
4. Marking that loan returned makes "L-01" available again.
