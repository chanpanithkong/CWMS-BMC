import { NextRequest, NextResponse } from "next/server";

const LOCALES = new Set(["en", "km", "zh"]);

/** Supports optional /en/*, /km/*, and /zh/* route prefixes by rewriting to the canonical path and persisting the locale cookie. */
export function middleware(request: NextRequest) {
  const { pathname } = request.nextUrl;
  const segments = pathname.split("/");
  const maybeLocale = segments[1];

  if (maybeLocale && LOCALES.has(maybeLocale)) {
    const rest = "/" + segments.slice(2).join("/");
    const url = request.nextUrl.clone();
    url.pathname = rest === "/" ? "/" : rest.replace(/\/+$/, "");
    const response = NextResponse.rewrite(url);
    response.cookies.set("cwds_lang", maybeLocale, { path: "/", maxAge: 60 * 60 * 24 * 365, sameSite: "lax" });
    return response;
  }

  return NextResponse.next();
}

export const config = {
  matcher: ["/((?!api|_next/static|_next/image|favicon.ico|.*\\..*).*)"],
};
