import { redirect } from "next/navigation";

// Panelin ayrı bir tanıtım sayfası yok (o iş docs/ altındaki proje sitesinde); doğrudan kıyas açılır.
export default function AnaSayfa() {
  redirect("/kiyas");
}
