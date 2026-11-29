// The ONE place that maps server icon keys (Tile.icon) to icon components
// (docs/scout/picture-tile-icons.md). Accepts Lucide kebab-case names plus a few
// semantic aliases; unknown keys fall back to a neutral dot so no tile is ever blank.
import type { ComponentType, SVGProps } from "react";
import {
  ArrowLeft, BadgeCheck, Ban, BookOpen, Building2, CalendarClock, CalendarX, Camera, Check, CircleCheck,
  CircleDot, CircleHelp, CircleX, ClipboardList, Clock, Coins, Copy, Download, FileText, Fingerprint, Flame,
  GraduationCap, HandCoins, House, IdCard, IndianRupee, Info, Keyboard, Landmark, Languages, Link, Map, MapPin,
  Mail, MessageSquareText, Mic, MicOff, Phone, Play, Printer, Receipt, Repeat, RotateCcw, Save, ScanFace,
  ScrollText, Share2, ShieldCheck, Smartphone, Stamp, Store, Triangle, TriangleAlert, Unlink, User, UserX, Users,
  Volume2, Wallet, Wheat, X, Hourglass, Shuffle, Signal, WifiOff, Monitor, Sprout,
} from "lucide-react";
import { IconBuildingBank, IconOld, IconWheelchair, IconWoman } from "@tabler/icons-react";

type IconProps = { size?: number; strokeWidth?: number; className?: string } & Omit<SVGProps<SVGSVGElement>, "ref">;
export type IconComponent = ComponentType<IconProps>;

const T = (C: ComponentType<{ size?: number; stroke?: number; className?: string }>): IconComponent =>
  function TablerIcon({ size, strokeWidth, className }: IconProps) {
    return <C size={size} stroke={strokeWidth} className={className} />;
  };

const Old = T(IconOld);
const Woman = T(IconWoman);
const Wheelchair = T(IconWheelchair);
const Bank = T(IconBuildingBank);

const MAP: Record<string, IconComponent> = {
  // answers
  check: Check, yes: Check, "circle-check": CircleCheck, x: X, no: X, "circle-x": CircleX,
  "circle-help": CircleHelp, help: CircleHelp, unknown: CircleHelp, dont_know: CircleHelp, "pata-nahi": CircleHelp,
  // schemes
  old: Old, elderly: Old, pension: Old, pension_oldage: Old, woman: Woman, widow: Woman, pension_widow: Woman,
  wheelchair: Wheelchair, disability: Wheelchair, pension_disability: Wheelchair, pension_unknown: Old,
  flame: Flame, gas: Flame, lpg: Flame, cylinder: Flame, wheat: Wheat, sprout: Sprout, kisan: Wheat, farmer: Wheat,
  pm_kisan: Wheat, "graduation-cap": GraduationCap, scholarship: GraduationCap,
  other: CircleDot, "circle-dot": CircleDot, more: CircleDot,
  // symptoms / facts
  ban: Ban, stopped: Ban, "calendar-x": CalendarX, never_started: CalendarX, clock: Clock, hourglass: Hourglass,
  "calendar-clock": CalendarClock, "indian-rupee": IndianRupee, rupee: IndianRupee, money: IndianRupee,
  wallet: Wallet, "hand-coins": HandCoins, coins: Coins, receipt: Receipt, partial: Coins,
  credited_cant_withdraw: Wallet, lpg_full_price: IndianRupee, lpg_subsidy_missing: HandCoins,
  lpg_booking_blocked: Ban, fingerprint: Fingerprint, finger: Fingerprint, "scan-face": ScanFace, face: ScanFace,
  "user-x": UserX, dead: UserX, users: Users, others: Users, user: User, person: User,
  shuffle: Shuffle, unlink: Unlink, link: Link, signal: Signal, "wifi-off": WifiOff, monitor: Monitor,
  // offices / documents
  landmark: Landmark, bank: Bank, "building-bank": Bank, "building-2": Building2, office: Building2,
  store: Store, csc: Store, house: House, home: House, panchayat: House,
  "id-card": IdCard, aadhaar: IdCard, id: IdCard, "book-open": BookOpen, passbook: BookOpen,
  smartphone: Smartphone, mobile: Smartphone, phone: Phone, stamp: Stamp, "file-text": FileText, form: FileText,
  document: FileText, "clipboard-list": ClipboardList, "scroll-text": ScrollText, letter: ScrollText,
  map: Map, "map-pin": MapPin, land: Map, mail: Mail, "message-square-text": MessageSquareText, sms: MessageSquareText,
  "badge-check": BadgeCheck, certificate: BadgeCheck, life_certificate: BadgeCheck, "shield-check": ShieldCheck,
  // UI
  mic: Mic, "mic-off": MicOff, "volume-2": Volume2, speaker: Volume2, repeat: Repeat, "rotate-ccw": RotateCcw,
  "arrow-left": ArrowLeft, languages: Languages, printer: Printer, download: Download, camera: Camera,
  "share-2": Share2, save: Save, info: Info, "triangle-alert": TriangleAlert, warning: TriangleAlert,
  keyboard: Keyboard, play: Play, copy: Copy, triangle: Triangle,
};

export function iconFor(key: string | null | undefined): IconComponent {
  if (!key) return CircleDot;
  const k = key.trim().toLowerCase();
  return MAP[k] ?? MAP[k.replace(/_/g, "-")] ?? MAP[k.replace(/-/g, "_")] ?? MAP[k.split(/[.:]/).pop() ?? ""] ?? CircleDot;
}

export function Icon({ name, size = 40, className }: { name: string | null | undefined; size?: number; className?: string }) {
  const C = iconFor(name);
  return <C size={size} strokeWidth={2} className={className} aria-hidden="true" />;
}
