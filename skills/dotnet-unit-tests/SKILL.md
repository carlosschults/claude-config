---
name: dotnet-unit-tests
description: Conventions for writing C#/.NET unit tests. Detects and follows the test framework and mocking library already used in the project (or the user's explicit request), defaulting to xUnit v3 + Shouldly + Moq otherwise. Use whenever the user asks to write, add, or update unit tests for a C#/.NET class or method (e.g. "unit tests for the X class", "write a unit test for Foo.Bar"). Not for integration tests.
---

# .NET Unit Test Conventions

Conventions for writing unit tests in C#/.NET. Apply these whenever asked to write, add, or update unit tests. If a requirement below can't be cleanly followed for a specific case, ask rather than silently deviating.

## Tool detection

Before writing any test, determine which test framework and mocking library to use, in this priority order:

1. **User specifies explicitly** (e.g. "use NUnit for this") — use that, no further checks needed.
2. **Existing tests in the project** — look at the test project(s) already in the repo (package references in the `.csproj`, `using` statements, attribute usage). If tests already use, say, NUnit + FakeItEasy, follow that instead of the defaults below. Match the existing project's convention rather than introducing a second stack.
3. **Default** — xUnit v3, Shouldly, Moq.

The naming, structure (`sut`/`CreateSut`), and assertion-style guidance below applies regardless of which framework/mocking library is in play — only the specific attributes/APIs change. See "Framework-specific notes" for the mapping.

## Naming

Use the Roy Osherove convention for test method names:

```
MethodUnderTest_StateUnderTest_ExpectedBehavior
```

Example: `CalculateDiscount_CustomerIsPremium_Returns20Percent`

## Structure: AAA with comments

Every test body is explicitly divided into three commented sections, even when a section is a single line:

```csharp
[Fact]
public void CalculateDiscount_CustomerIsPremium_Returns20Percent()
{
    // Arrange
    var sut = CreateSut();
    var customer = new Customer { Tier = CustomerTier.Premium };

    // Act
    var discount = sut.CalculateDiscount(customer);

    // Assert
    discount.ShouldBe(0.20m);
}
```

(Substitute `[Test]` for `[Fact]` if the project uses NUnit — the AAA structure and comments stay the same.)

## System under test: `sut` + `CreateSut()`

- Always name the instance being tested `sut`.
- Always construct it via a static factory method, `CreateSut(...)`, rather than calling `new` directly in each test. Give every constructor dependency an optional parameter with a sensible default (a real instance, a fake/mock default, or similar), so most tests call `CreateSut()` with no arguments and only the tests that care about a specific dependency override it.

```csharp
private static DiscountCalculator CreateSut(
    IPricingRules? pricingRules = null,
    ILogger<DiscountCalculator>? logger = null)
{
    return new DiscountCalculator(
        pricingRules ?? Mock.Of<IPricingRules>(),
        logger ?? NullLogger<DiscountCalculator>.Instance);
}
```

This is the main defense against blast-radius problems: if the SUT's constructor changes (new dependency, reordered params, etc.), only `CreateSut` needs to change — not every test.

## Assertions

- Use Shouldly for all assertions (`.ShouldBe`, `.ShouldContain`, `.ShouldBeNull`, `.ShouldThrow`, etc.), never `Assert.*` — unless the user explicitly asks for standard `Assert`-style assertions for a given case, in which case use `Assert.*` there instead.
- When asserting multiple properties of the same result, prefer `ShouldSatisfyAllConditions` over separate assert statements, so every failing condition is reported at once instead of stopping at the first.
- **NUnit's `Assert.Multiple`** is fine to use if the user asks for it or the project already uses it, but it only aggregates failures from NUnit's own `Assert.*`/`Assert.That` calls made inside the block — it does not catch or collect failures from Shouldly's `ShouldBe`-style assertions (Shouldly throws its own exception type, not the one `Assert.Multiple` catches), so a Shouldly failure inside the block still aborts immediately instead of being collected alongside the rest. If Shouldly is in use and the goal is "report every failing condition at once," reach for `ShouldSatisfyAllConditions` instead — it's Shouldly's equivalent. Only use NUnit's native `Assert.That` inside an `Assert.Multiple` block when the user specifically wants that mechanism.
- **Avoid overspecification.** Assert on what the test is actually about, not the full shape of every object involved. Don't lock down incidental details (unrelated properties, exact collection ordering when order isn't meaningful, internal formatting) that are likely to change for unrelated reasons and would force edits to unrelated tests. This is a judgment call — when in doubt, assert less, not more.
- **Reduce repeated assertion blocks.** If the same multi-line assertion shows up across many tests, extract it into a helper method (e.g. `AssertLabelHasOneResult(result)`) instead of repeating it. This also helps overspecification, since the shape of the check lives in one place.
- **Decimal comparisons** are exact with `ShouldBe` and need no special handling — fine to use directly, as in the discount example above.
- **Double/float comparisons** should use a tolerance rather than exact equality, since binary floating-point arithmetic can introduce small representation errors: `result.ShouldBe(expected, tolerance: 0.0001)`. If the SUT works in `decimal` throughout (typical for money/discount-style domains), this usually won't come up.

## Tests that can fail

A test is only worth having if it fails when the behaviour breaks.

- **Independent expected values.** Take the expected value from a literal, a
  worked example or the spec. Never compute it the way the code does
  (`items.Sum(i => i.Price)` as the expected total of a method that sums
  prices): such a test passes by construction.
- **Mocks that tell the truth.** Set up a mock only with responses the real
  dependency can give: return types, nulls, exceptions and edge cases as the
  real implementation, its documentation or a recorded response shows them.
  A mock that returns what the real thing never would makes the test pass
  against behaviour that doesn't exist.
- **Through the public interface.** Check results through the SUT's public
  members, not by reading private fields through reflection, querying the
  database behind it or inspecting log output, unless that output is the
  behaviour under test.
- **Specific exceptions.** Assert the exception type the code throws
  (`Should.Throw<ArgumentOutOfRangeException>(...)`), and its message or
  parameter name when that matters, never `Should.Throw<Exception>`.
- **Assertions that run.** No assertions inside a loop over a collection that
  may be empty (assert the count first), and every async call awaited, so the
  assertion runs before the test ends.

## Mocking

- Prefer **state-based verification** over interaction-based verification. Assert on what the SUT returns or on the observable state of a real collaborator, rather than checking that a method was called.
- Only fall back to interaction verification (`mock.Verify(...)` in Moq, `A.CallTo(...).MustHaveHappened()` in FakeItEasy, etc.) when there's genuinely no observable state to assert against — e.g. the point of the test is a side effect with no return value or visible state change (like confirming a notification was sent).
- For simple default dependencies passed into `CreateSut`, use the lightweight default-fake helper for whichever library is in play (`Mock.Of<T>()` for Moq, `A.Fake<T>()` for FakeItEasy). Use full setup (`new Mock<T>()`, or `A.CallTo(...).Returns(...)`) only when the test needs specific behavior from the dependency.

## Parameterized tests

When multiple tests differ only in their input/expected values, use a single parameterized test instead of writing near-duplicate single-case tests — `[Theory]` + `[InlineData]` (or `[MemberData]`/`TheoryData<>` for complex values) in xUnit, `[TestCase]` (or `[TestCaseSource]`) in NUnit.

```csharp
[Theory]
[InlineData(CustomerTier.Standard, 0.00)]
[InlineData(CustomerTier.Premium, 0.20)]
[InlineData(CustomerTier.Vip, 0.35)]
public void CalculateDiscount_ForTier_ReturnsExpectedPercentage(CustomerTier tier, decimal expected)
{
    // Arrange
    var sut = CreateSut();
    var customer = new Customer { Tier = tier };

    // Act
    var discount = sut.CalculateDiscount(customer);

    // Assert
    discount.ShouldBe(expected);
}
```

Keep the Osherov-style name, just describing the general case rather than one specific value.

## Property-based testing — flag, don't implement

While writing tests, watch for cases that generalize better as a property than as a handful of example-based cases — e.g. a pure function with a mathematical invariant (`Reverse(Reverse(x)) == x`), round-trip conversions (serialize → deserialize returns the original), idempotency, or "for all inputs in this range, this holds." When you notice one:

- **Flag it** to the user in your response (what the property would be, roughly), and note that a property-based library (FsCheck or CsCheck are the common .NET options) would suit it.
- **Do not** implement the property-based test or add the dependency yourself unless the user asks you to — this is a suggestion, not an action to take unprompted.
- Still write the normal example-based test(s) for the scenario in the meantime.

## Test file and project location

- Mirror the existing repo's layout: match the existing test project's folder/namespace structure relative to the class under test, and follow its file-per-class convention if one exists (typically `{ClassName}Tests.cs`).
- If there's no existing convention to follow (e.g. first test in a new area) and it isn't obvious from the surrounding project structure, ask rather than inventing one.

## Async tests

- Async test methods return `async Task`, never `async void`.
- Avoid timing-based waits (`Task.Delay` as a synchronization mechanism, sleep-and-hope patterns) inside tests — prefer a fake/virtual clock or a deterministic completion signal from the collaborator instead. Flag it if the SUT itself doesn't support that and would require a real delay to test.
- Prefer `TestContext.Current.CancellationToken` (xUnit v3) — or the framework's equivalent ambient token — over `CancellationToken.None` or a manually constructed token, for tests that exercise cancellation.

## Keeping test classes manageable

If a test class grows too large or starts covering clearly distinct concerns (e.g. different methods of the SUT, or different scenarios like "happy path" vs. "validation failures"), split it into multiple test classes grouped by concern, e.g. `DiscountCalculatorTests`, `DiscountCalculatorValidationTests`. Each still uses its own private `CreateSut()` (or a shared one via a base/fixture class if duplication becomes significant).

## Framework-specific notes

**xUnit v3** (default):
- No `using Xunit.Abstractions` — it's internal now. Inject `ITestOutputHelper` via constructor as before, but don't reference the `Abstractions` namespace.
- `IAsyncLifetime` now inherits `IAsyncDisposable` — implement `InitializeAsync` and `DisposeAsync`; don't also implement `IDisposable.Dispose` on the same class, only one will be called.
- Attributes: `[Fact]` / `[Theory]` / `[InlineData]` / `[MemberData]`.

**NUnit** (if detected in the project):
- Attributes: `[Test]` / `[TestCase]` / `[TestCaseSource]`.
- Setup/teardown via `[SetUp]`/`[TearDown]` rather than constructor/`IDisposable`, if that's the existing project's pattern — follow whichever the project already does.

**Mocking library mapping** (whichever is detected/requested):
- Moq: `Mock.Of<T>()`, `new Mock<T>()`, `mock.Verify(...)`.
- FakeItEasy: `A.Fake<T>()`, `A.CallTo(...).Returns(...)`, `A.CallTo(...).MustHaveHappened()`.
- NSubstitute: `Substitute.For<T>()`, `sub.Received()`.

## Ask, don't guess

Ambiguity here tends to lock in wrong behavior that has to be rewritten later, so default to asking over guessing. That said, not every judgment call rises to that level — use your own judgment for small, easily-reversible stylistic choices, and always ask about the ones that affect correctness or intent:

**Use your own judgment for**, without stopping to ask:
- Whether a specific scenario is a new `[Fact]`/`[Test]` or a variant that folds into an existing `[Theory]`/`[TestCase]`.
- Minor naming phrasing within the established convention.

**Always ask about:**
- A SUT constructor dependency that's ambiguous to fake vs. use for real (e.g. unclear if it's meant to be a heavy/slow real dependency in tests).
- A test that would need to assert on something that looks like it might be overspecifying, with no clear signal about what "the point" of that assertion is.
- The expected behavior of the SUT for a given scenario, if it isn't obvious from the code or stated by the user (don't infer intended business logic from implementation details alone).
- Whether existing tests should be modified/reused or new ones added.
- Grouping or splitting test classes, if not obvious from existing codebase conventions.
- Test file/project location, if no existing convention is evident.

If in doubt, ask.
